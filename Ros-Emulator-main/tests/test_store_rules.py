import sys
import types
import unittest
from pathlib import Path
from unittest import mock


CLIENT_TOOLS = Path(__file__).resolve().parents[2] / "RosOfflineReborn" / "tools"
sys.path.insert(0, str(CLIENT_TOOLS))

from offline_store import store_rules
import cc_stub_player


class FakePackage:
    def __init__(self):
        self.items = {}

    def add_item(self, item_id, count):
        self.items[item_id] = self.items.get(item_id, 0) + count


class FakePlayer:
    def __init__(self, gp=100):
        self.gp = gp
        self.yuanbao = 0
        self.payYuanbao = 0
        self.currencyList = []
        self._ros_cosmetics_owned = set()
        self.dtsWearableAppearanceList = []
        self.dtsShowWearableAppearanceList = []
        self.dtsAppearancePackage = FakePackage()
        self.repertoryPackage = FakePackage()
        self.recordMallGoods = {}
        self.clientBuyTimes = {}


class StoreRulesTests(unittest.TestCase):
    def test_purchase_uses_catalog_price_and_current_balance(self):
        plan = store_rules.purchase_plan(501, 2, {501: {}}, 35, 100)

        self.assertEqual(plan, (501, 2, 70, 30))

    def test_purchase_rejects_unknown_goods_and_insufficient_funds(self):
        with self.assertRaises(store_rules.StoreRuleError):
            store_rules.purchase_plan(999, 1, {501: {}}, 0, 100)
        with self.assertRaises(store_rules.StoreRuleError):
            store_rules.purchase_plan(501, 2, {501: {}}, 35, 69)

    def test_purchase_rejects_non_positive_quantity(self):
        with self.assertRaises(store_rules.StoreRuleError):
            store_rules.purchase_plan(501, 0, {501: {}}, 0, 100)

    def test_equip_requires_persisted_ownership(self):
        self.assertEqual(store_rules.require_owned("501", [501, 502]), 501)
        self.assertFalse(store_rules.is_owned(503, [501, 502]))
        with self.assertRaises(store_rules.StoreRuleError):
            store_rules.require_owned(503, [501, 502])

    def test_filter_owned_deduplicates_and_ignores_invalid_ids(self):
        self.assertEqual(
            store_rules.filter_owned([501, "501", "bad", 502], [501]),
            [501],
        )

    def test_affordability_rejects_insufficient_or_invalid_balances(self):
        self.assertTrue(store_rules.can_afford(20, 20))
        self.assertFalse(store_rules.can_afford(21, 20))
        self.assertFalse(store_rules.can_afford(-1, 20))


class StoreIntegrationTests(unittest.TestCase):
    def _patched_store(self, currency_id=1):
        mall = types.ModuleType("mall_utils")
        mall.getAvailableMallGoodsDictByTime = lambda: {501: {}}
        mall.getMallGoodItemPrice = lambda goods_id: 35
        mall.getMallGoodItemCurrencyID = lambda goods_id: currency_id
        const = types.ModuleType("const")
        const.MallCurrencyType = types.SimpleNamespace(
            GP=1, YUANBAO=2, PAY_YUANBAO=3)
        return mock.patch.dict(sys.modules, {"mall_utils": mall, "const": const})

    def test_purchase_debits_balance_and_grants_owned_appearance(self):
        player = FakePlayer()
        with self._patched_store(), mock.patch.object(cc_stub_player, "_w"):
            with mock.patch.object(cc_stub_player, "_resolve_mall_good_items",
                                   return_value=[601]), \
                    mock.patch.object(cc_stub_player, "_looks_prop_type",
                                      return_value="WearableAppearanceType"), \
                    mock.patch.object(cc_stub_player, "_notify_looks_ui_updated"), \
                    mock.patch.object(cc_stub_player, "_persist_account_inventory"), \
                    mock.patch.object(cc_stub_player, "_enter_item_display"):
                self.assertTrue(cc_stub_player._base_buy_mall_goods(player, 501, 2))

        self.assertEqual(player.gp, 30)
        self.assertEqual(player._ros_cosmetics_owned, {601})
        self.assertEqual(player.dtsWearableAppearanceList, [601])
        self.assertEqual(player.dtsAppearancePackage.items, {601: 2})

    def test_failed_purchase_does_not_change_balance_or_ownership(self):
        player = FakePlayer(gp=69)
        with self._patched_store(), mock.patch.object(cc_stub_player, "_w"):
            self.assertFalse(cc_stub_player._base_buy_mall_goods(player, 501, 2))
        self.assertEqual(player.gp, 69)
        self.assertEqual(player._ros_cosmetics_owned, set())
        self.assertEqual(player.recordMallGoods, {})

    def test_purchase_debits_pay_currency_not_free_currency(self):
        player = FakePlayer()
        player.payYuanbao = 100
        player.yuanbao = 25
        with self._patched_store(currency_id=3), mock.patch.object(cc_stub_player, "_w"):
            with mock.patch.object(cc_stub_player, "_resolve_mall_good_items",
                                   return_value=[601]), \
                    mock.patch.object(cc_stub_player, "_looks_prop_type",
                                      return_value="WearableAppearanceType"), \
                    mock.patch.object(cc_stub_player, "_notify_looks_ui_updated"), \
                    mock.patch.object(cc_stub_player, "_persist_account_inventory"), \
                    mock.patch.object(cc_stub_player, "_enter_item_display"):
                self.assertTrue(cc_stub_player._base_buy_mall_goods(player, 501, 1))
        self.assertEqual(player.payYuanbao, 65)
        self.assertEqual(player.yuanbao, 25)

    def test_equip_requires_purchase_ownership(self):
        player = FakePlayer()
        with mock.patch.object(cc_stub_player, "_w"), \
                mock.patch.object(cc_stub_player, "_looks_prop_type",
                               return_value="WearableAppearanceType"), \
                mock.patch.object(cc_stub_player, "_looks_wearable_slot",
                                  return_value=None), \
                mock.patch.object(cc_stub_player, "_notify_looks_ui_updated"), \
                mock.patch.object(cc_stub_player, "_persist_account_inventory"):
            self.assertFalse(cc_stub_player._base_equip_appearance(player, 601))
            player._ros_cosmetics_owned.add(601)
            self.assertTrue(cc_stub_player._base_equip_appearance(player, 601))
        self.assertEqual(player.dtsShowWearableAppearanceList, [601])

    def test_client_currency_check_uses_actual_balance(self):
        player = cc_stub_player.StubPlayer.__new__(cc_stub_player.StubPlayer)
        player.gp = 10
        player.currencyList = []
        with self._patched_store(), mock.patch.object(cc_stub_player, "_w"):
            self.assertTrue(player.hasEnoughCurrency(1, 10))
            self.assertFalse(player.hasEnoughCurrency(1, 11))


if __name__ == "__main__":
    unittest.main()

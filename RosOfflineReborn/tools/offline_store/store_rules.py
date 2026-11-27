class StoreRuleError(ValueError):
    pass


def _integer(value, label):
    if isinstance(value, bool):
        raise StoreRuleError("%s must be an integer" % label)
    try:
        result = int(value)
    except (TypeError, ValueError, OverflowError):
        raise StoreRuleError("%s must be an integer" % label)
    if isinstance(value, float) and value != result:
        raise StoreRuleError("%s must be an integer" % label)
    return result


def normalize_ids(values):
    normalized = []
    try:
        iterator = iter(values)
    except TypeError:
        return normalized
    for value in iterator:
        try:
            item_id = _integer(value, "appearance id")
        except StoreRuleError:
            continue
        if item_id > 0 and item_id not in normalized:
            normalized.append(item_id)
    return normalized


def filter_owned(values, owned_ids):
    owned = set(normalize_ids(owned_ids))
    return [item_id for item_id in normalize_ids(values) if item_id in owned]


def require_available_good(goods_id, available_goods):
    good_id = _integer(goods_id, "goods id")
    if good_id <= 0:
        raise StoreRuleError("Goods id must be positive")

    try:
        keys = available_goods.keys()
    except AttributeError:
        raise StoreRuleError("The store catalog is unavailable")

    for key in keys:
        try:
            if _integer(key, "catalog goods id") == good_id:
                return good_id
        except StoreRuleError:
            continue
    raise StoreRuleError("This item is not currently available")


def purchase_plan(goods_id, count, available_goods, price, balance):
    good_id = require_available_good(goods_id, available_goods)
    quantity = _integer(count, "quantity")
    cost_per_item = _integer(price, "price")
    current_balance = _integer(balance, "balance")

    if quantity <= 0:
        raise StoreRuleError("Quantity must be positive")
    if cost_per_item < 0:
        raise StoreRuleError("Price cannot be negative")
    if current_balance < 0:
        raise StoreRuleError("Currency balance cannot be negative")

    total = cost_per_item * quantity
    if total > current_balance:
        raise StoreRuleError("Insufficient currency")
    return good_id, quantity, total, current_balance - total


def can_afford(amount, balance):
    try:
        required = _integer(amount, "amount")
        current_balance = _integer(balance, "balance")
    except StoreRuleError:
        return False
    return required >= 0 and current_balance >= required and current_balance >= 0


def require_owned(appearance_id, owned_ids):
    item_id = _integer(appearance_id, "appearance id")
    if item_id <= 0 or item_id not in set(normalize_ids(owned_ids)):
        raise StoreRuleError("You must own this appearance before equipping it")
    return item_id


def is_owned(appearance_id, owned_ids):
    try:
        require_owned(appearance_id, owned_ids)
    except StoreRuleError:
        return False
    return True

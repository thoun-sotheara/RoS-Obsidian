# -*- coding: utf-8 -*-

name = "场景地图总表"

imports = ["types_map"]

types = \
{
	"BattleGroundChallengeCupMap":
	{
		"description": "擂台赛地图",
		"name": "擂台赛地图",
		"type":
		{
			"__inherit__": "BattleGroundMap",
			"components": {},
		},
	},
	"BattleGroundCustomMap":
	{
		"description": "自定义大逃杀地图",
		"name": "自定义大逃杀地图",
		"type":
		{
			"__inherit__": "BattleGroundMap",
			"components": {},
		},
	},
	"BattleGroundMap":
	{
		"description": "大逃杀地图",
		"name": "大逃杀地图",
		"type":
		{
			"__implements__": ["iMatchConfig"],
			"__inherit__": "ResMapBase",
			"components":
			{
				"PREPARE_TIME":
				{
					"description": "准备时间",
					"index": 1,
					"name": "准备时间",
					"type": "Integer",
				},
				"WEATHER_CONTROL":
				{
					"description": "天气控制",
					"index": 2,
					"name": "天气控制",
					"type":
					{
						"__inherit__": "Composite",
						"components":
						{
							"DEFAULT_WEATHER_ID":
							{
								"description": "默认天气",
								"index": 1,
								"name": "默认天气",
								"type": "Integer",
							},
							"WEATHER_CONTROL_RANK":
							{
								"description": "排位赛天气控制表ID",
								"index": 2,
								"name": "排位赛天气控制表ID",
								"type":
								{
									"__inherit__": "Integer",
									"default": -1,
								},
							},
							"WEATHER_CONTROL_ZOMBIE":
							{
								"description": "僵尸模式天气控制表ID",
								"index": 3,
								"name": "僵尸模式天气控制表ID",
								"type":
								{
									"__inherit__": "Integer",
									"default": -1,
								},
							},
						},
					},
				},
				"BATTLE_GROUND_PARAM":
				{
					"description": "大逃杀参数索引",
					"index": 3,
					"name": "大逃杀参数索引",
					"type": "Integer",
				},
			},
		},
	},
	"BattleGroundQuickModeMap":
	{
		"description": "【大逃杀】快速模式地图",
		"name": "【大逃杀】快速模式地图",
		"type":
		{
			"__inherit__": "BattleGroundMap",
			"components": {},
		},
	},
	"BattleGroundTutorialMap":
	{
		"description": "大逃杀教学地图",
		"name": "大逃杀教学地图",
		"type":
		{
			"__inherit__": "DungeonMap",
			"components":
			{
				"BATTLE_GROUND_PARAM":
				{
					"description": "大逃杀参数索引",
					"index": 3,
					"name": "大逃杀参数索引",
					"type": "Integer",
				},
			},
		},
	},
	"BattleMap":
	{
		"description": "竞技场地图",
		"name": "竞技场地图",
		"type":
		{
			"__implements__": ["iMatchConfig"],
			"__inherit__": "ResMapBase",
			"components":
			{
				"GAME_TIME":
				{
					"description": "竞技时间",
					"index": 2,
					"name": "竞技时间",
					"type": "Integer",
				},
				"KILL_NUM":
				{
					"description": "击败人数",
					"index": 3,
					"name": "击败人数",
					"type": "Integer",
				},
				"IS_5V5_MODE":
				{
					"default": False,
					"description": "是否为5V5模式",
					"index": 4,
					"name": "是否为5V5模式",
					"type": "Boolean",
				},
				"SHOW_FRIEND_HINT":
				{
					"description": "是否显示友军标记",
					"index": 5,
					"name": "是否显示友军标记",
					"type": "Boolean",
				},
				"SHOW_ENEMY_HINT":
				{
					"description": "是否显示敌军标记",
					"index": 6,
					"name": "是否显示敌军标记",
					"type": "Boolean",
				},
				"IS_PVP_MODE":
				{
					"default": False,
					"description": "是否PVP模式",
					"index": 7,
					"name": "是否PVP模式",
					"type": "Boolean",
				},
			},
		},
	},
	"BlastMap":
	{
		"description": "爆破地图",
		"name": "爆破地图",
		"type":
		{
			"__implements__": ["iMatchConfig"],
			"__inherit__": "ResMapBase",
			"components":
			{
				"ROUND_TIME":
				{
					"description": "竞技时间",
					"index": 1,
					"name": "竞技时间",
					"type": "Integer",
				},
				"ROUND_NUM":
				{
					"description": "回合数",
					"index": 2,
					"name": "回合数",
					"type": "Integer",
				},
				"BLAST_TIME":
				{
					"description": "C4爆炸时间",
					"index": 3,
					"name": "C4爆炸时间",
					"type": "Integer",
				},
			},
		},
	},
	"ChallengeMap":
	{
		"description": "1V1竞技场地图",
		"name": "1V1竞技场地图",
		"type":
		{
			"__inherit__": "ResMapBase",
			"components":
			{
				"ROBOT_AI":
				{
					"description": "Robot AI配置",
					"index": 1,
					"name": "Robot AI配置（角色ID->BT文件）",
					"type":
					{
						"__inherit__": "Dict",
						"keytype": "Integer",
						"valuetype": "String",
					},
				},
			},
		},
	},
	"CutInMap":
	{
		"description": "中途可加入副本",
		"name": "中途可加入副本",
		"type":
		{
			"__inherit__": "DungeonMap",
			"components":
			{
				"IS_TEAM_CREATE":
				{
					"description": "是否可以组队创建",
					"index": 1,
					"name": "是否可以组队创建",
					"type": "Boolean",
				},
				"MIN_TEAM_CREATE":
				{
					"description": "组队创建最小人数",
					"index": 2,
					"name": "组队创建最小人数",
					"type": "Integer",
				},
				"MAX_TEAM_CREATE":
				{
					"description": "组队创建最大人数",
					"index": 3,
					"name": "组队创建最大人数",
					"type": "Integer",
				},
				"MAX_LEVEL":
				{
					"description": "主角最大等级",
					"index": 4,
					"name": "主角最大等级",
					"type": "Integer",
				},
				"MIN_LEVEL":
				{
					"description": "主角最小等级",
					"index": 5,
					"name": "主角最小等级",
					"type": "Integer",
				},
				"CAMP_RELATION":
				{
					"description": "阵营关系",
					"index": 6,
					"name": "阵营关系",
					"type": "CampTypeEnum",
				},
			},
		},
	},
	"DamijingMap":
	{
		"description": "大秘境",
		"name": "大秘境",
		"type":
		{
			"__inherit__": "DungeonMap",
			"components":
			{
				"TOTAL_MONSTERS":
				{
					"description": "怪物数量",
					"index": 1,
					"name": "怪物数量",
					"type": "Integer",
				},
			},
		},
	},
	"DungeonMap":
	{
		"description": "副本地图",
		"name": "副本地图",
		"type":
		{
			"__inherit__": "ResMapBase",
			"components":
			{
				"GAME_BT":
				{
					"description": "流程BT",
					"index": 1,
					"name": "流程BT",
					"type": "String",
				},
				"UI_TYPE":
				{
					"description": "UI种类",
					"index": 2,
					"name": "UI种类",
					"type":
					{
						"__inherit__": "EnumInteger",
						"default": 0,
						"enumerators": ((0, "NOTHING"), (1, "ROUND"), (2, "PROGRESS"), (3, "ROUND_PEOPLE")),
					},
				},
				"MONSTER_BOTTOM_NOISE":
				{
					"description": "怪物叫声底噪",
					"index": 3,
					"name": "怪物叫声底噪",
					"type": "String",
				},
				"CAN_REBORN":
				{
					"description": "是否可以复活",
					"index": 4,
					"name": "是否可以复活",
					"type": "Boolean",
				},
				"OPEN_GROWTH":
				{
					"description": "是否开启战斗内成长",
					"index": 4,
					"name": "是否开启战斗内成长",
					"type": "Boolean",
				},
				"MONSTER_LEVEL_MULTI_FACTOR":
				{
					"description": "怪物等级乘系数",
					"index": 5,
					"name": "怪物等级乘系数",
					"type":
					{
						"__inherit__": "Float",
						"default": 1.0,
					},
				},
				"MONSTER_LEVEL_ADD_FACTOR":
				{
					"description": "怪物等级加系数",
					"index": 6,
					"name": "怪物等级加系数",
					"type": "Float",
				},
				"MONSTER_LEVEL_UPPER_LIMIT":
				{
					"description": "怪物等级上限",
					"index": 7,
					"name": "怪物等级上限",
					"type": "Integer",
				},
				"OPEN_AUTO_SHOOT":
				{
					"description": "打开自动射击",
					"index": 8,
					"name": "打开自动射击",
					"type": "Boolean",
				},
				"MONSTER_LEVEL_LOWER_LIMIT":
				{
					"description": "怪物等级下限",
					"index": 8,
					"name": "怪物等级下限",
					"type": "Integer",
				},
				"HIDE_PLAYER":
				{
					"description": "隐藏主角",
					"index": 9,
					"name": "隐藏主角",
					"type": "Boolean",
				},
				"OPEN_GRADE_RESULT":
				{
					"default": False,
					"description": "胜利界面开启评分结果",
					"index": 10,
					"name": "胜利界面开启评分结果",
					"type": "Boolean",
				},
				"SHOW_BUILDINGS":
				{
					"default": False,
					"description": "是否显示副本内建筑物",
					"index": 11,
					"name": "是否显示副本内建筑物",
					"type": "Boolean",
				},
				"PLANE_MAP_ID":
				{
					"description": "位面入口地图ID",
					"index": 12,
					"name": "位面入口地图ID",
					"type": "Integer",
				},
				"PLANE_AREA_ID":
				{
					"description": "位面入口区域ID",
					"index": 13,
					"name": "位面入口区域ID",
					"type": "Integer",
				},
				"SHOW_BATTLE_INFO":
				{
					"default": False,
					"description": "是否显示BATTLEINFO",
					"index": 14,
					"name": "是否显示BATTLEINFO",
					"type": "Boolean",
				},
			},
		},
	},
	"GoldRatioParam":
	{
		"description": "金币获取比例参数设置",
		"name": "金币获取比例参数设置",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"GOLD_PEOPLE_NUM":
				{
					"description": "剩余人数大于等于",
					"index": 1,
					"name": "剩余人数大于等于",
					"type":
					{
						"__inherit__": "Integer",
						"default": 1,
					},
				},
				"GOLD_RATIO":
				{
					"description": "金币获取比例",
					"index": 2,
					"name": "金币获取比例",
					"type":
					{
						"__inherit__": "Float",
						"default": 0.0,
					},
				},
			},
		},
	},
	"HallMap":
	{
		"description": "大厅场景",
		"name": "大厅场景",
		"type":
		{
			"__inherit__": "ResMapBase",
			"components": {},
		},
	},
	"LegionDefendMap":
	{
		"description": "军团守护",
		"name": "军团守护",
		"type":
		{
			"__inherit__": "CutInMap",
			"components":
			{
				"MAX_PLAYERS_NUM":
				{
					"description": "副本最大人数",
					"index": 1,
					"name": "副本最大人数",
					"type": "Integer",
				},
			},
		},
	},
	"LegionDungeonMap":
	{
		"description": "军团副本地图",
		"name": "军团副本地图",
		"type":
		{
			"__inherit__": "DungeonMap",
			"components": {},
		},
	},
	"LegionWarMap":
	{
		"description": "公会战",
		"name": "竞技场地图",
		"type":
		{
			"__implements__": ["iMatchConfig"],
			"__inherit__": "ResMapBase",
			"components":
			{
				"GAME_BT":
				{
					"description": "流程BT",
					"index": 0,
					"name": "流程BT",
					"type": "String",
				},
			},
		},
	},
	"LigeanceSourceMap":
	{
		"description": "军团资源副本",
		"name": "军团资源副本",
		"type":
		{
			"__inherit__": "CutInMap",
			"components":
			{
				"MAX_PLAYERS_NUM":
				{
					"description": "副本最大人数",
					"index": 1,
					"name": "副本最大人数",
					"type": "Integer",
				},
			},
		},
	},
	"MapBase":
	{
		"description": "地图基础模板（请不要直接使用）",
		"name": "地图基础模板（请不要直接使用）",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"NAME":
				{
					"description": "地图名称",
					"index": 1,
					"name": "地图名称",
					"type": "String",
				},
				"LEVEL_PATH":
				{
					"description": "地图元素配置文件路径",
					"index": 2,
					"name": "地图元素配置文件路径",
					"type": "String",
				},
				"FORBID_DRIVE":
				{
					"description": "地图禁止上车,默认不禁止",
					"index": 4,
					"name": "地图禁止上车,默认不禁止",
					"type": "Boolean",
				},
				"NEED_LIGHTING":
				{
					"description": "是否需要闪电效果",
					"index": 5,
					"name": "是否需要闪电效果",
					"type": "Boolean",
				},
				"LOADING_BG":
				{
					"description": "loading背景图",
					"index": 6,
					"name": "loading背景图",
					"type": "String",
				},
				"HINTMINDISTANCE":
				{
					"index": 7,
					"name": "界面提示最近攻击怪剔除距离",
					"type": "Integer",
				},
				"HINTMAXDISTANCE":
				{
					"index": 8,
					"name": "界面提示最远攻击怪剔除距离",
					"type": "Integer",
				},
				"HINTMINIDLEDISTANCE":
				{
					"index": 9,
					"name": "界面提示最近闲置怪剔除距离",
					"type": "Integer",
				},
				"HINTMAXIDLEDISTANCE":
				{
					"index": 10,
					"name": "界面提示最远闲置怪剔除距离",
					"type": "Integer",
				},
				"BAN_RESTORE_HP":
				{
					"description": "禁用自动回血",
					"index": 11,
					"name": "禁用自动回血",
					"type": "Boolean",
				},
				"BAN_RESTORE_SHIELD":
				{
					"description": "禁用自动回盾",
					"index": 11,
					"name": "禁用自动回盾",
					"type": "Boolean",
				},
				"FROZEN_EXTRA_PROP":
				{
					"description": "固定附加条目数值",
					"index": 11,
					"name": "固定附加条目数值",
					"type": "Boolean",
				},
				"EXTRA_PROP_FORBID_LIST":
				{
					"description": "禁用附加条目列表",
					"index": 11,
					"name": "禁用附加条目列表",
					"type":
					{
						"__inherit__": "List",
						"elementtype":
						{
							"__inherit__": "EnumInteger",
							"default": 1,
							"enumerators": ((1, "基本条目"), (2, "套装条目"), (3, "枪械改造"), (4, "特殊武器")),
						},
					},
				},
				"BAN_SKILL":
				{
					"description": "禁用技能",
					"index": 11,
					"name": "禁用技能",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "Integer",
					},
				},
				"MAP_UI_INFO":
				{
					"description": "地图UI配置",
					"index": 12,
					"name": "地图UI配置",
					"type": "Integer",
				},
				"MOVE_SPEED_RATIO":
				{
					"description": "移动速度因子",
					"index": 13,
					"name": "移动速度因子",
					"type":
					{
						"__inherit__": "Float",
						"default": 1.0,
					},
				},
				"IS_HIGH_SPEED":
				{
					"description": "是否高速移动",
					"index": 14,
					"name": "是否高速移动",
					"type": "Boolean",
				},
				"RESET_VEHICLE_ON_BLOCK":
				{
					"index": 15,
					"name": "敌车卡住是否需要重置",
					"type": "Boolean",
				},
				"IS_PUBLISH":
				{
					"index": 16,
					"name": "地图是否正式外放",
					"type": "Boolean",
				},
				"MIN_Y":
				{
					"index": 17,
					"name": "地图y方向最小值",
					"type": "Float",
				},
				"SHARE_DATAS":
				{
					"index": 18,
					"name": "分享内容列表",
					"type": "Float",
				},
				"MAP_BOT_INFO":
				{
					"index": 30,
					"name": "BOT参数列表",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "Integer",
					},
				},
			},
		},
	},
	"MatchModeParam":
	{
		"description": "PVP不同模式下的参数设置",
		"name": "PVP不同模式下的参数设置",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"MATCH_MIN_NUM":
				{
					"description": "匹配成功的最小人数",
					"index": 1,
					"name": "匹配成功的最小人数",
					"type":
					{
						"__inherit__": "Integer",
						"default": 1,
					},
				},
				"TEAM_SIZE":
				{
					"description": "阵营最大人数",
					"index": 2,
					"name": "阵营最大人数",
					"type":
					{
						"__inherit__": "Integer",
						"default": 3,
					},
				},
				"GOLD_RATIO_PARAM":
				{
					"description": "金币获取比例参数",
					"index": 3,
					"name": "金币获取比例参数",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "GoldRatioParam",
					},
				},
				"GOLD_NUM":
				{
					"description": "金币直接进击杀者包剩余人数",
					"index": 3,
					"name": "金币直接进击杀者包剩余人数",
					"type":
					{
						"__inherit__": "Integer",
						"default": 1,
					},
				},
				"GAME_NEW_MIN_NUM":
				{
					"description": "新手局最小人数",
					"index": 4,
					"name": "新手局最小人数",
					"type":
					{
						"__inherit__": "Integer",
						"default": 1,
					},
				},
				"GAME_NEW_MAX_NUM":
				{
					"description": "新手局最大人数",
					"index": 5,
					"name": "新手局最大人数",
					"type":
					{
						"__inherit__": "Integer",
						"default": 10,
					},
				},
				"GAME_BOT_MIN_NUM":
				{
					"description": "BOT局最小人数",
					"index": 6,
					"name": "BOT局最小人数",
					"type":
					{
						"__inherit__": "Integer",
						"default": 1,
					},
				},
				"GAME_BOT_MAX_NUM":
				{
					"description": "BOT局最大人数",
					"index": 7,
					"name": "BOT局最大人数",
					"type":
					{
						"__inherit__": "Integer",
						"default": 10,
					},
				},
			},
		},
	},
	"PropEntityGroup":
	{
		"description": "可选entity group",
		"name": "可选entity group",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"EntityGroupId":
				{
					"description": "entityGroupId编号",
					"index": 1,
					"name": "entityGroupId编号",
					"type": "Integer",
				},
				"Prob":
				{
					"description": "概率",
					"index": 2,
					"name": "概率",
					"type": "Float",
				},
			},
		},
	},
	"PropEntityGroupPool":
	{
		"description": "可选entityGroup池",
		"name": "可选entityGroup池",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"Pool":
				{
					"description": "可选entityGroup池",
					"index": 1,
					"name": "可选entityGroup池：右键增加entityGroup池",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "PropEntityGroup",
					},
				},
				"Prob":
				{
					"description": "概率",
					"index": 2,
					"name": "概率",
					"type": "Float",
				},
			},
		},
	},
	"RacingMap":
	{
		"description": "载具竞速场地图",
		"name": "载具竞速场地图",
		"type":
		{
			"__implements__": ["iMatchConfig"],
			"__inherit__": "RacingMapBase",
			"components": {},
		},
	},
	"RacingMapBase":
	{
		"description": "载具竞速场地图(基类)",
		"name": "载具竞速场地图(基类)",
		"type":
		{
			"__inherit__": "ResMapBase",
			"components":
			{
				"RACE_LINE_ID":
				{
					"description": "比赛路线ID",
					"index": 1,
					"name": "比赛路线ID",
					"type": "Integer",
				},
				"RACE_ROUND":
				{
					"description": "跑的圈数",
					"index": 2,
					"name": "跑的圈数",
					"type": "Integer",
				},
				"START_LINE_ID":
				{
					"description": "起始判断区域ID",
					"index": 2,
					"name": "起始判断区域ID",
					"type": "Integer",
				},
				"FINISH_LINE_ID":
				{
					"description": "终点判断区域ID",
					"index": 3,
					"name": "终点判断区域ID",
					"type": "Integer",
				},
				"GAME_BT":
				{
					"description": "流程BT",
					"index": 4,
					"name": "流程BT",
					"type": "String",
				},
				"MAX_RACER_NUMBER":
				{
					"description": "人数",
					"index": 5,
					"name": "人数",
					"type": "Integer",
				},
			},
		},
	},
	"ResMapBase":
	{
		"description": "地图基础模板（请不要直接使用）",
		"name": "地图基础模板（请不要直接使用）",
		"type":
		{
			"__inherit__": "MapBase",
			"components":
			{
				"RESOURCE_PATH":
				{
					"description": "场景资源路径",
					"index": 1,
					"name": "场景资源路径",
					"type": "String",
				},
				"BGM_PATH":
				{
					"description": "背景音乐路径",
					"index": 2,
					"name": "背景音乐路径",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "String",
					},
				},
				"AUDIO_EVENT_PATH":
				{
					"description": "场景音效路径",
					"index": 3,
					"name": "场景音效路径",
					"type": "String",
				},
				"PRE_LOAD_ASSET":
				{
					"description": "场景需要预加载的资源路径",
					"index": 4,
					"name": "场景需要预加载的资源路径",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "String",
					},
				},
				"DETOUR_RANGE":
				{
					"description": "寻路网格的加载距离",
					"index": 5,
					"name": "寻路网格的加载距离",
					"type":
					{
						"__inherit__": "Integer",
						"default": 1000,
					},
				},
				"ROAD_FILE":
				{
					"description": "主干道路点文件",
					"index": 6,
					"name": "主干道路点文件",
					"type": "String",
				},
				"VIEW_RANGE":
				{
					"description": "场景模型加载距离",
					"index": 7,
					"name": "场景模型加载距离",
					"type": "Integer",
				},
				"MAP_RANGE":
				{
					"description": "地图范围（minx, minz, maxx, maxz）",
					"index": 8,
					"name": "地图范围",
					"type": "Vector4",
				},
				"REBORN_TIME":
				{
					"default": 20.0,
					"description": "复活时间",
					"index": 9,
					"name": "复活时间",
					"type": "Float",
				},
				"VEHICLE_SPEED_BUFF":
				{
					"description": "载具速度加成比例（百分数）",
					"index": 10,
					"name": "载具速度加成比例（百分数）",
					"type": "Float",
				},
				"ENABLE_VEHICLE_AWARD":
				{
					"description": "是否掉落载具道具",
					"index": 11,
					"name": "是否掉落载具道具",
					"type": "Boolean",
				},
				"SHARE_INFO":
				{
					"description": "分享规则",
					"index": 12,
					"name": "分享规则",
					"type": "SHARE_RULE",
				},
			},
		},
	},
	"SHARE_RULE":
	{
		"description": "分享规则",
		"name": "分享规则",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"SHARE_IDS":
				{
					"description": "分享索引列表",
					"index": 1,
					"name": "分享数据索引列表",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "Integer",
					},
				},
				"LEVEL_VALUES":
				{
					"description": "数值门限列表",
					"index": 2,
					"name": "数值门限列表",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "Integer",
					},
				},
			},
		},
	},
	"SingleBattleMap":
	{
		"description": "单人竞技场地图",
		"name": "单人竞技场地图",
		"type":
		{
			"__implements__": ["iMatchConfig"],
			"__inherit__": "ResMapBase",
			"components":
			{
				"MAX_PLAYERS_NUM":
				{
					"description": "开启时的最大人数",
					"index": 1,
					"name": "开启时的最大人数",
					"type": "Integer",
				},
				"MIN_PLAYERS_NUM":
				{
					"description": "开启时的最小人数",
					"index": 2,
					"name": "开启时的最小人数",
					"type": "Integer",
				},
				"KILL_NUM":
				{
					"description": "击败人数",
					"index": 3,
					"name": "击败人数",
					"type": "Integer",
				},
				"GAME_TIME":
				{
					"description": "竞技时间",
					"index": 4,
					"name": "竞技时间",
					"type": "Integer",
				},
				"IS_PVP_MODE":
				{
					"default": False,
					"description": "是否PVP模式",
					"index": 7,
					"name": "是否PVP模式",
					"type": "Boolean",
				},
				"SAFE_DISTANCE":
				{
					"description": "复活点的安全距离",
					"index": 10,
					"name": "复活点的安全距离",
					"type": "Integer",
				},
			},
		},
	},
	"TimeTrialRacingMap":
	{
		"description": "载具计时赛地图",
		"name": "载具计时赛地图",
		"type":
		{
			"__inherit__": "RacingMapBase",
			"components":
			{
				"COMBO_POINT_THRESH_VALUE":
				{
					"description": "积分奖励翻倍门限N",
					"index": 1,
					"name": "积分奖励翻倍门限N",
					"type": "Integer",
				},
				"COMBO_SHOW_NUMBER":
				{
					"description": "COMBO显示门限",
					"index": 2,
					"name": "COMBO显示门限",
					"type": "Integer",
				},
				"COMBOS_TRIGGER_CLIP":
				{
					"description": "触发音效combo门限列表",
					"index": 3,
					"name": "触发音效combo门限列表",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "Integer",
					},
				},
				"CLIP_RES":
				{
					"description": "音效资源路径",
					"index": 4,
					"name": "音效资源路径",
					"type": "String",
				},
			},
		},
	},
	"TownImgPos":
	{
		"description": "城镇图片及坐标",
		"name": "城镇图片及坐标",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"IMG":
				{
					"description": "图片路径",
					"index": 1,
					"name": "图片路径",
					"type": "String",
				},
				"POS":
				{
					"description": "坐标",
					"index": 2,
					"name": "坐标",
					"type": "Vector2",
				},
				"SCALE":
				{
					"description": "缩放",
					"index": 3,
					"name": "缩放",
					"type": "Float",
				},
			},
		},
	},
	"VehicleArenaMap":
	{
		"description": "载具竞技场地图",
		"name": "载具竞技场地图",
		"type":
		{
			"__inherit__": "ResMapBase",
			"components": {},
		},
	},
	"VehicleBattleMap":
	{
		"description": "车战",
		"name": "车战",
		"type":
		{
			"__implements__": ["iMatchConfig"],
			"__inherit__": "ResMapBase",
			"components":
			{
				"GAME_TIME":
				{
					"description": "竞技时间",
					"index": 1,
					"name": "竞技时间",
					"type": "Integer",
				},
				"GAME_BT":
				{
					"description": "流程BT",
					"index": 2,
					"name": "流程BT",
					"type": "String",
				},
				"KILL_NUM":
				{
					"description": "击败人数",
					"index": 3,
					"name": "击败人数",
					"type": "Integer",
				},
			},
		},
	},
	"WildDungeonMap":
	{
		"description": "荒野副本地图",
		"name": "荒野副本地图(荒野多人事件)",
		"type":
		{
			"__inherit__": "CutInMap",
			"components":
			{
				"MAX_PLAYERS_NUM":
				{
					"description": "副本最大人数",
					"index": 1,
					"name": "副本最大人数",
					"type": "Integer",
				},
				"MIN_PLAYERS_NUM":
				{
					"description": "副本最小人数",
					"index": 2,
					"name": "副本最小人数",
					"type": "Integer",
				},
				"Forbid_TIME":
				{
					"description": "禁入时限",
					"index": 3,
					"name": "禁入时限(秒)",
					"type": "Float",
				},
				"DEATH_TIMES_OUT":
				{
					"description": "退出死亡次数",
					"index": 4,
					"name": "退出死亡次数",
					"type": "Integer",
				},
				"LIFE_TIME":
				{
					"description": "荒野副本存在时长",
					"index": 5,
					"name": "荒野副本存在时长(秒)",
					"type": "Float",
				},
				"WIPE_IS_FAIL":
				{
					"description": "团灭后是否失败",
					"index": 6,
					"name": "团灭后是否失败",
					"type": "Boolean",
				},
				"SHOW_BUILDINGS":
				{
					"default": False,
					"description": "是否显示副本内建筑物",
					"index": 7,
					"name": "是否显示副本内建筑物",
					"type": "Boolean",
				},
			},
		},
	},
	"iMatchConfig":
	{
		"description": "PVP匹配配置",
		"name": "PVP匹配配置",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"MATCH_MAX_DELTA":
				{
					"description": "匹配中的最大人数差",
					"index": 2,
					"name": "匹配中的最大人数差",
					"type":
					{
						"__inherit__": "Integer",
						"default": 1,
					},
				},
				"ROBOT_AI_CAMP_1":
				{
					"description": "阵营0 Robot AI配置",
					"index": 4,
					"name": "阵营0 Robot AI配置（角色ID->BT文件）",
					"type":
					{
						"__inherit__": "Dict",
						"keytype": "Integer",
						"valuetype": "String",
					},
				},
				"MAP_MODE_PARAM":
				{
					"description": "不同模式下的匹配参数",
					"index": 5,
					"name": "不同模式参数配置 (mode -> 参数)",
					"type":
					{
						"__inherit__": "Dict",
						"keytype": "Integer",
						"valuetype": "MatchModeParam",
					},
				},
				"ROBOT_AI_CAMP_2":
				{
					"description": "阵营1 Robot AI配置",
					"index": 5,
					"name": "阵营1 Robot AI配置（角色ID->BT文件）",
					"type":
					{
						"__inherit__": "Dict",
						"keytype": "Integer",
						"valuetype": "String",
					},
				},
				"JOIN_TIME_LIMIT":
				{
					"description": "中途加入时间限制",
					"index": 6,
					"name": "中途加入时间限制（分钟）",
					"type": "Float",
				},
				"JOIN_KILL_LIMIT":
				{
					"description": "中途加入人头限制",
					"index": 6,
					"name": "中途加入人头限制",
					"type": "Integer",
				},
			},
		},
	},
}

data = \
{
	20:
	{
		"type": "HallMap",
		"value":
		{
			"DETOUR_RANGE": 0,
			"LEVEL_PATH": "data_level_20.py",
			"NAME": "大厅场景",
			"RESOURCE_PATH": "scene/hall",
			"SHARE_INFO": {},
		},
	},
	100:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "MPVE/levels/mpve1.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_100.py",
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAP_UI_INFO": 100,
			"MONSTER_BOTTOM_NOISE": "TPS/amb/amb_dazhouye",
			"NAME": "游匪的逆袭",
			"OPEN_GRADE_RESULT": True,
			"PRE_LOAD_ASSET": ["item/xiutz_chest03/xiutz_chest03.gim", "character/monsters/jiangshiguai/jiangshiguai_hit.gim", "character/monsters/panbiantoumu/panbiantoumu.gim", "character/monsters/jiangshiguai/l4d_hunter_bainshen02_lod.gim", "character/monsters/jiangshiguai/jiangshiguai_hit.gim", "character/monsters/jiangshiguai/l4d_hunter_bainshen01_lod.gim", "character/monsters/gangdun/gangdun.gim", "character/monsters/gangdun/gangdun_hit.gim", "effect/fx/character/huidun.sfx", "weapon/m4a1/m4a1.gim", "effect/fx/weapon/fire_jiqiang.sfx", "effect/fx/weapon/jiqiang_tuowei.sfx", "props/yaoxiang/yaoxiang.gim", "effect/fx/scene/diaoluo_bai.sfx", "effect/fx/scene/diaoluo_bai_xiaoshi.sfx", "effect/fx/scene/diaoluo_bai_shiqu.sfx", "effect/fx/scene/diaoluo_bai_shiqu_bao.sfx", "effect/fx/icon/wusha.sfx", "effect/fx/scene/diaoluo_lan.sfx", "effect/fx/weapon/2001.sfx", "effect/fx/scene/diaoluo_lan_xiaoshi.sfx", "effect/fx/scene/diaoluo_lan_shiqu.sfx", "effect/fx/scene/diaoluo_lan_shiqu_bao.sfx", "effect/fx/icon/shisha.sfx", "effect/fx/character/huixue.sfx"],
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/zymj001",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [3],
			},
			"SHOW_BATTLE_INFO": True,
			"UI_TYPE": 1,
		},
	},
	101:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "test/level/level1.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_101.py",
			"LOADING_BG": "ui/images/loading/bg_loading_04.png",
			"NAME": "荒野大副本2",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [3],
			},
			"UI_TYPE": 1,
		},
	},
	102:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "MPVE/levels/mpve2.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_102.py",
			"LOADING_BG": "ui/images/loading/bg_loading_oasis.png",
			"NAME": "致命讯号",
			"OPEN_GRADE_RESULT": True,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [3],
			},
			"SHOW_BATTLE_INFO": True,
			"UI_TYPE": 1,
			"VIEW_RANGE": 2000,
		},
	},
	103:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "MPVE/levels/mpve3.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_103.py",
			"MAP_UI_INFO": 103,
			"NAME": "废都觅踪",
			"OPEN_GRADE_RESULT": True,
			"OPEN_GROWTH": True,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/zymj002",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [3],
			},
			"SHOW_BATTLE_INFO": True,
			"UI_TYPE": 1,
		},
	},
	104:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "MPVE/levels/mpve4.xml",
			"LEVEL_PATH": "data_level_104.py",
			"NAME": "暗度陈仓",
			"OPEN_GRADE_RESULT": True,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [3],
			},
			"SHOW_BATTLE_INFO": True,
			"UI_TYPE": 1,
		},
	},
	105:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "MPVE/levels/mpve5.xml",
			"LEVEL_PATH": "data_level_105.py",
			"NAME": "血战赛博坦",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	106:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/newcomer/levels/newcomer1.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1000,
			"LEVEL_PATH": "data_level_106.py",
			"NAME": "新手场景测试地图",
			"PRE_LOAD_ASSET": ["item/yz_bal_door01/yz_bal_door01.gim", "weapon/m4a1/m4a1.gim", "character/monsters/john_connor/john_connor.gim", "character/monsters/john_connor/john_connor_hit.gim", "character/monsters/t505/t505.gim", "character/monsters/t505/t505_hit.gim", "character/terminator_final/terminator_final_body_m4a1.gim", "character/monsters/putongshibing/putongshibing.gim", "character/monsters/putongshibing/putongshibing_hit.gim", "character/monsters/t666/t666.gim", "character/monsters/t666/t666_hit.gim", "vehicle/crusher_xiaoguai/hit.gim", "vehicle/crusher/baozha.gim", "character/camera/camera.gim", "character/monsters/jixiezhanshi/jixiezhanshi.gim", "character/monsters/jixiezhanshi/jixiezhanshi_hit.gim", "weapon/paodan/paodan.gim", "weapon/sg_m870/sg_m870.gim"],
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz_rookie",
			"ROAD_FILE": "roads/data_level_1001.roads",
			"SHARE_INFO": {},
		},
	},
	107:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "MPVE/levels/mpve1.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_1503.py",
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MONSTER_BOTTOM_NOISE": "TPS/amb/amb_dazhouye",
			"NAME": "军团战副本-测试用",
			"OPEN_GRADE_RESULT": True,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/pvp_legionwar",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	108:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "MPVE/levels/mpve1.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_108.py",
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MONSTER_BOTTOM_NOISE": "TPS/amb/amb_dazhouye",
			"NAME": "帮派战空场景-测试用",
			"OPEN_GRADE_RESULT": True,
			"PRE_LOAD_ASSET": ["item/xiutz_chest03/xiutz_chest03.gim", "character/monsters/jiangshiguai/jiangshiguai_hit.gim", "character/monsters/panbiantoumu/panbiantoumu.gim", "character/monsters/jiangshiguai/l4d_hunter_bainshen02_lod.gim", "character/monsters/jiangshiguai/jiangshiguai_hit.gim", "character/monsters/jiangshiguai/l4d_hunter_bainshen01_lod.gim", "character/monsters/gangdun/gangdun.gim", "character/monsters/gangdun/gangdun_hit.gim", "effect/fx/character/huidun.sfx", "weapon/m4a1/m4a1.gim", "effect/fx/weapon/fire_jiqiang.sfx", "effect/fx/weapon/jiqiang_tuowei.sfx", "props/yaoxiang/yaoxiang.gim", "effect/fx/scene/diaoluo_bai.sfx", "effect/fx/scene/diaoluo_bai_xiaoshi.sfx", "effect/fx/scene/diaoluo_bai_shiqu.sfx", "effect/fx/scene/diaoluo_bai_shiqu_bao.sfx", "effect/fx/icon/wusha.sfx", "effect/fx/scene/diaoluo_lan.sfx", "effect/fx/weapon/2001.sfx", "effect/fx/scene/diaoluo_lan_xiaoshi.sfx", "effect/fx/scene/diaoluo_lan_shiqu.sfx", "effect/fx/scene/diaoluo_lan_shiqu_bao.sfx", "effect/fx/icon/shisha.sfx", "effect/fx/character/huixue.sfx"],
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/pvp_legionwar",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	200:
	{
		"type": "BattleMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"FORBID_DRIVE": True,
			"GAME_TIME": 300,
			"KILL_NUM": 30,
			"LEVEL_PATH": "data_level_200.py",
			"LOADING_BG": "ui/images/loading/bg_loading_02.png",
			"NAME": "竞技场-上帝之城",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"SHOW_ENEMY_HINT": True,
			"SHOW_FRIEND_HINT": True,
		},
	},
	201:
	{
		"type": "BattleMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"FORBID_DRIVE": True,
			"GAME_TIME": 300,
			"KILL_NUM": 30,
			"LEVEL_PATH": "data_level_201.py",
			"LOADING_BG": "ui/images/loading/bg_loading_02.png",
			"NAME": "竞技场-火车站",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"SHOW_ENEMY_HINT": True,
			"SHOW_FRIEND_HINT": True,
		},
	},
	202:
	{
		"type": "BattleMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"FORBID_DRIVE": True,
			"GAME_TIME": 300,
			"KILL_NUM": 30,
			"LEVEL_PATH": "data_level_202.py",
			"LOADING_BG": "ui/images/loading/bg_loading_02.png",
			"NAME": "竞技场-远山水坝",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"SHOW_ENEMY_HINT": True,
			"SHOW_FRIEND_HINT": True,
		},
	},
	203:
	{
		"type": "BattleMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"FORBID_DRIVE": True,
			"GAME_TIME": 300,
			"KILL_NUM": 30,
			"LEVEL_PATH": "data_level_203.py",
			"LOADING_BG": "ui/images/loading/bg_loading_02.png",
			"NAME": "竞技场-废弃车站",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"SHOW_ENEMY_HINT": True,
			"SHOW_FRIEND_HINT": True,
		},
	},
	204:
	{
		"type": "BattleMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_SKILL": [1, 3],
			"BGM_PATH": ["music/pvp/pvp"],
			"EXTRA_PROP_FORBID_LIST": [1, 2, 3, 4],
			"FORBID_DRIVE": True,
			"FROZEN_EXTRA_PROP": True,
			"GAME_TIME": 300,
			"IS_5V5_MODE": True,
			"IS_PVP_MODE": True,
			"JOIN_KILL_LIMIT": 30,
			"JOIN_TIME_LIMIT": 3.0,
			"KILL_NUM": 50,
			"LEVEL_PATH": "data_level_204.py",
			"LOADING_BG": "ui/images/loading/bg_loading_02.png",
			"NAME": "团队战-星空补给站",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xingkbjz",
			"ROBOT_AI_CAMP_1": [[10002, "robot_10002.xml"], [10003, "robot_10003.xml"], [10005, "robot_10002.xml"], [10006, "robot_10003.xml"]],
			"ROBOT_AI_CAMP_2": [[10002, "robot_10002_b1.xml"], [10003, "robot_10003_b1.xml"], [10005, "robot_10002_b1.xml"], [10006, "robot_10003_b1.xml"]],
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [2, 10],
				"SHARE_IDS": [1, 2],
			},
			"SHOW_ENEMY_HINT": True,
			"SHOW_FRIEND_HINT": True,
		},
	},
	206:
	{
		"type": "BattleMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"FORBID_DRIVE": True,
			"GAME_TIME": 300,
			"KILL_NUM": 30,
			"LEVEL_PATH": "data_level_206.py",
			"LOADING_BG": "ui/images/loading/bg_loading_test.png",
			"NAME": "竞技场-街区",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/cover_test",
			"SHARE_INFO": {},
			"SHOW_FRIEND_HINT": True,
		},
	},
	207:
	{
		"type": "BattleMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"FORBID_DRIVE": True,
			"GAME_TIME": 300,
			"KILL_NUM": 50,
			"LEVEL_PATH": "data_level_207.py",
			"LOADING_BG": "ui/images/loading/bg_loading_02.png",
			"NAME": "竞技场-街区",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/cover_test",
			"SHARE_INFO": {},
			"SHOW_ENEMY_HINT": True,
			"SHOW_FRIEND_HINT": True,
		},
	},
	208:
	{
		"type": "BattleMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_SKILL": [1, 3],
			"BGM_PATH": ["music/pvp/pvp"],
			"EXTRA_PROP_FORBID_LIST": [1, 2, 3, 4],
			"FORBID_DRIVE": True,
			"FROZEN_EXTRA_PROP": True,
			"GAME_TIME": 300,
			"IS_5V5_MODE": True,
			"IS_PVP_MODE": True,
			"JOIN_KILL_LIMIT": 30,
			"JOIN_TIME_LIMIT": 3.0,
			"KILL_NUM": 50,
			"LEVEL_PATH": "data_level_208.py",
			"LOADING_BG": "ui/images/loading/bg_loading_04.png",
			"NAME": "团队战-激战贫民窟",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/lijiang_dxjy",
			"ROBOT_AI_CAMP_1": [[10002, "robot_10002.xml"], [10003, "robot_10003.xml"], [10005, "robot_10002.xml"], [10006, "robot_10003.xml"]],
			"ROBOT_AI_CAMP_2": [[10002, "robot_10002_b1.xml"], [10003, "robot_10003_b1.xml"], [10005, "robot_10002_b1.xml"], [10006, "robot_10003_b1.xml"]],
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [2, 10],
				"SHARE_IDS": [1, 2],
			},
			"SHOW_ENEMY_HINT": True,
			"SHOW_FRIEND_HINT": True,
		},
	},
	209:
	{
		"type": "BattleMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_SKILL": [1, 2, 3],
			"FORBID_DRIVE": True,
			"GAME_TIME": 480,
			"KILL_NUM": 50,
			"LEVEL_PATH": "data_level_209.py",
			"LOADING_BG": "ui/images/loading/bg_loading_04.png",
			"NAME": "竞技场-dust2",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/lj_lijgc",
			"SHARE_INFO": {},
			"SHOW_FRIEND_HINT": True,
		},
	},
	210:
	{
		"type": "BattleMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_SKILL": [1, 2, 3],
			"FORBID_DRIVE": True,
			"GAME_TIME": 480,
			"KILL_NUM": 50,
			"LEVEL_PATH": "data_level_210.py",
			"LOADING_BG": "ui/images/loading/bg_loading_04.png",
			"NAME": "团队战-夺命街区",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/gysm_rd",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [2, 10],
				"SHARE_IDS": [1, 2],
			},
			"SHOW_FRIEND_HINT": True,
		},
	},
	211:
	{
		"type": "BattleMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_SKILL": [1, 3],
			"EXTRA_PROP_FORBID_LIST": [1, 2, 3, 4],
			"FORBID_DRIVE": True,
			"FROZEN_EXTRA_PROP": True,
			"GAME_TIME": 300,
			"IS_5V5_MODE": True,
			"IS_PVP_MODE": True,
			"JOIN_KILL_LIMIT": 30,
			"JOIN_TIME_LIMIT": 3.0,
			"KILL_NUM": 50,
			"LEVEL_PATH": "data_level_211.py",
			"LOADING_BG": "ui/images/loading/bg_loading_04.png",
			"NAME": "团队战-远洋黑金",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/krbpt",
			"ROBOT_AI_CAMP_1": [[10002, "robot_10002.xml"], [10003, "robot_10003.xml"], [10005, "robot_10002.xml"], [10006, "robot_10003.xml"]],
			"ROBOT_AI_CAMP_2": [[10002, "robot_10002_b1.xml"], [10003, "robot_10003_b1.xml"], [10005, "robot_10002_b1.xml"], [10006, "robot_10003_b1.xml"]],
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [2, 10],
				"SHARE_IDS": [1, 2],
			},
			"SHOW_ENEMY_HINT": True,
			"SHOW_FRIEND_HINT": True,
		},
	},
	216:
	{
		"type": "BattleMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_SKILL": [0, 1, 2, 3],
			"FORBID_DRIVE": True,
			"GAME_TIME": 60,
			"IS_5V5_MODE": True,
			"KILL_NUM": 5,
			"LEVEL_PATH": "data_level_216.py",
			"LOADING_BG": "ui/images/loading/bg_loading_02.png",
			"NAME": "竞技场-街区5v5",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/cover_test",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [2, 10],
				"SHARE_IDS": [1, 2],
			},
			"SHOW_ENEMY_HINT": True,
			"SHOW_FRIEND_HINT": True,
		},
	},
	230:
	{
		"type": "SingleBattleMap",
		"value":
		{
			"FORBID_DRIVE": True,
			"GAME_TIME": 480,
			"IS_PVP_MODE": True,
			"KILL_NUM": 20,
			"LEVEL_PATH": "data_level_230.py",
			"LOADING_BG": "ui/images/loading/bg_loading_06.png",
			"MATCH_MAX_DELTA": 5,
			"MAX_PLAYERS_NUM": 10,
			"MIN_PLAYERS_NUM": 2,
			"NAME": "个人战-丽江古城",
			"REBORN_TIME": 3.0,
			"RESOURCE_PATH": "scene/lj_lijgc",
			"ROBOT_AI_CAMP_1": [[10002, "robot_10002.xml"], [10003, "robot_10003.xml"], [10005, "robot_10002.xml"], [10006, "robot_10003.xml"]],
			"ROBOT_AI_CAMP_2": [[10002, "robot_10002_b1.xml"], [10003, "robot_10003_b1.xml"], [10005, "robot_10002_b1.xml"], [10006, "robot_10003_b1.xml"]],
			"SAFE_DISTANCE": 300,
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [2, 10],
				"SHARE_IDS": [1, 2],
			},
		},
	},
	231:
	{
		"type": "SingleBattleMap",
		"value":
		{
			"FORBID_DRIVE": True,
			"GAME_TIME": 480,
			"IS_PVP_MODE": True,
			"KILL_NUM": 20,
			"LEVEL_PATH": "data_level_231.py",
			"LOADING_BG": "ui/images/loading/bg_loading_06.png",
			"MATCH_MAX_DELTA": 5,
			"MAX_PLAYERS_NUM": 10,
			"MIN_PLAYERS_NUM": 2,
			"NAME": "个人战-南瓜乐园",
			"REBORN_TIME": 3.0,
			"RESOURCE_PATH": "scene/ylc_henly",
			"ROBOT_AI_CAMP_1": [[10002, "robot_10002_single.xml"], [10003, "robot_10003_single.xml"], [10005, "robot_10002_single.xml"], [10006, "robot_10003_single.xml"]],
			"ROBOT_AI_CAMP_2": [[10002, "robot_10002_b1.xml"], [10003, "robot_10003_b1.xml"], [10005, "robot_10002_b1.xml"], [10006, "robot_10003_b1.xml"]],
			"SAFE_DISTANCE": 300,
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [2, 10],
				"SHARE_IDS": [1, 2],
			},
		},
	},
	232:
	{
		"type": "SingleBattleMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BGM_PATH": ["music/pvp/pvp"],
			"FORBID_DRIVE": True,
			"GAME_TIME": 480,
			"IS_PVP_MODE": True,
			"JOIN_KILL_LIMIT": 16,
			"JOIN_TIME_LIMIT": 6.0,
			"KILL_NUM": 20,
			"LEVEL_PATH": "data_level_232.py",
			"LOADING_BG": "ui/images/loading/bg_loading_06.png",
			"MATCH_MAX_DELTA": 5,
			"MAX_PLAYERS_NUM": 10,
			"MIN_PLAYERS_NUM": 4,
			"NAME": "个人战-夺命街区",
			"REBORN_TIME": 3.0,
			"RESOURCE_PATH": "scene/gysm_rd",
			"ROBOT_AI_CAMP_1": [[10002, "robot_10002_single.xml"], [10003, "robot_10003_single.xml"], [10005, "robot_10002_single.xml"], [10006, "robot_10003_single.xml"]],
			"ROBOT_AI_CAMP_2": [[10002, "robot_10002_b1.xml"], [10003, "robot_10003_b1.xml"], [10005, "robot_10002_b1.xml"], [10006, "robot_10003_b1.xml"]],
			"SAFE_DISTANCE": 300,
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [2, 10],
				"SHARE_IDS": [1, 2],
			},
		},
	},
	240:
	{
		"type": "BlastMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_SKILL": [1, 3],
			"BGM_PATH": ["music/pvp/pvp"],
			"BLAST_TIME": 40,
			"EXTRA_PROP_FORBID_LIST": [1, 2, 3, 4],
			"FORBID_DRIVE": True,
			"FROZEN_EXTRA_PROP": True,
			"LEVEL_PATH": "data_level_240.py",
			"LOADING_BG": "ui/images/loading/bg_loading_06.png",
			"NAME": "爆破战-夺命街区",
			"RESOURCE_PATH": "scene/gysm_rd",
			"ROUND_NUM": 5,
			"ROUND_TIME": 150,
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [2, 10],
				"SHARE_IDS": [1, 2],
			},
		},
	},
	241:
	{
		"type": "BlastMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BGM_PATH": ["music/pvp/pvp"],
			"BLAST_TIME": 40,
			"EXTRA_PROP_FORBID_LIST": [1, 2, 3, 4],
			"FORBID_DRIVE": True,
			"FROZEN_EXTRA_PROP": True,
			"LEVEL_PATH": "data_level_241.py",
			"LOADING_BG": "ui/images/loading/bg_loading_06.png",
			"NAME": "爆破战-南瓜乐园",
			"RESOURCE_PATH": "scene/ylc_henly",
			"ROUND_NUM": 5,
			"ROUND_TIME": 150,
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [2, 10],
				"SHARE_IDS": [1, 2],
			},
		},
	},
	250:
	{
		"type": "ChallengeMap",
		"value":
		{
			"FORBID_DRIVE": True,
			"LEVEL_PATH": "data_level_250.py",
			"LOADING_BG": "ui/images/loading/bg_loading_02.png",
			"NAME": "决斗场-上帝之城",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
		},
	},
	251:
	{
		"type": "ChallengeMap",
		"value":
		{
			"BGM_PATH": ["music/pvp/pvp"],
			"FORBID_DRIVE": True,
			"LEVEL_PATH": "data_level_251.py",
			"LOADING_BG": "ui/images/loading/bg_loading_02.png",
			"NAME": "决斗场-青瓦庭院",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/lijiang_dxjy",
			"ROBOT_AI": [[10002, "robot_10002_fight.xml"], [10003, "robot_10003_fight.xml"], [10006, "robot_10003_fight.xml"], [10005, "robot_10002_fight.xml"]],
			"SHARE_INFO": {},
		},
	},
	300:
	{
		"type": "VehicleArenaMap",
		"value":
		{
			"FORBID_DRIVE": True,
			"LEVEL_PATH": "data_level_300.py",
			"LOADING_BG": "ui/images/loading/bg_loading_02.png",
			"NAME": "竞技场-上帝之城",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
		},
	},
	400:
	{
		"type": "RacingMap",
		"value":
		{
			"ENABLE_VEHICLE_AWARD": True,
			"FINISH_LINE_ID": 9008,
			"FORBID_DRIVE": True,
			"GAME_BT": "race/400/stages.xml",
			"IS_HIGH_SPEED": True,
			"LEVEL_PATH": "data_level_400.py",
			"LOADING_BG": "ui/images/loading/bg_loading_06.png",
			"MAX_RACER_NUMBER": 8,
			"NAME": "绝望之地",
			"RACE_LINE_ID": 10001,
			"RACE_ROUND": 3,
			"REBORN_TIME": 20.0,
			"RESET_VEHICLE_ON_BLOCK": True,
			"RESOURCE_PATH": "scene/track",
			"ROAD_FILE": "roads/data_level_400.roads",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [2, 10],
				"SHARE_IDS": [1, 2],
			},
			"START_LINE_ID": 9000,
			"VEHICLE_SPEED_BUFF": 50,
			"VIEW_RANGE": 4000,
		},
	},
	450:
	{
		"type": "VehicleBattleMap",
		"value":
		{
			"ENABLE_VEHICLE_AWARD": True,
			"FROZEN_EXTRA_PROP": True,
			"GAME_BT": "race/450/stages.xml",
			"GAME_TIME": 600,
			"KILL_NUM": 10,
			"LEVEL_PATH": "data_level_450.py",
			"NAME": "车战尝试",
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO": {},
			"VEHICLE_SPEED_BUFF": 50,
		},
	},
	501:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "RandomTask/hy1/stages.xml",
			"LEVEL_PATH": "data_level_501.py",
			"MONSTER_LEVEL_ADD_FACTOR": -3.0,
			"NAME": "荒野小副本1",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	502:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "RandomTask/hy2/stages.xml",
			"LEVEL_PATH": "data_level_502.py",
			"MONSTER_LEVEL_ADD_FACTOR": -3.0,
			"NAME": "荒野小副本2",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/track",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	503:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "RandomTask/hy3/stages.xml",
			"LEVEL_PATH": "data_level_503.py",
			"MONSTER_LEVEL_ADD_FACTOR": -3.0,
			"NAME": "荒野小副本3",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xg_qiusgl",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	504:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "RandomTask/hy4/stages.xml",
			"LEVEL_PATH": "data_level_504.py",
			"MONSTER_LEVEL_ADD_FACTOR": -3.0,
			"NAME": "荒野小副本4",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/home",
			"SHARE_INFO": {},
			"UI_TYPE": 2,
		},
	},
	505:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "RandomTask/hy5/stages.xml",
			"LEVEL_PATH": "data_level_505.py",
			"MONSTER_LEVEL_ADD_FACTOR": -3.0,
			"NAME": "荒野小副本5",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/track",
			"ROAD_FILE": "roads/data_level_400.roads",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	506:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "RandomTask/hy6/stages.xml",
			"LEVEL_PATH": "data_level_506.py",
			"MONSTER_LEVEL_ADD_FACTOR": -3.0,
			"NAME": "荒野小副本6",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/zymj002",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	600:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "RandomTask/jd1/stages.xml",
			"LEVEL_PATH": "data_level_600.py",
			"NAME": "据点事件1",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	700:
	{
		"type": "BattleGroundMap",
		"value":
		{
			"AUDIO_EVENT_PATH": "tps/amb_dts/amb_day",
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"BATTLE_GROUND_PARAM": 799,
			"DETOUR_RANGE": 4000,
			"IS_PUBLISH": True,
			"JOIN_TIME_LIMIT": 1.17,
			"LEVEL_PATH": "data_level_700.py",
			"MAP_BOT_INFO": [700, 7001, 7002],
			"MAP_MODE_PARAM":
			[
				[
					1,
					{
						"GAME_BOT_MAX_NUM": 12,
						"GAME_BOT_MIN_NUM": 5,
						"GAME_NEW_MAX_NUM": 1,
						"MATCH_MIN_NUM": 45,
						"TEAM_SIZE": 120,
					},
				],
				[
					2,
					{
						"GAME_BOT_MAX_NUM": 6,
						"GAME_BOT_MIN_NUM": 4,
						"GAME_NEW_MAX_NUM": 2,
						"GAME_NEW_MIN_NUM": 2,
						"MATCH_MIN_NUM": 48,
						"TEAM_SIZE": 60,
					},
				],
				[
					4,
					{
						"GAME_BOT_MAX_NUM": 8,
						"GAME_BOT_MIN_NUM": 4,
						"GAME_NEW_MAX_NUM": 4,
						"GAME_NEW_MIN_NUM": 4,
						"MATCH_MIN_NUM": 48,
						"TEAM_SIZE": 60,
					},
				],
				[
					5,
					{
						"GAME_BOT_MIN_NUM": 5,
						"GAME_NEW_MAX_NUM": 5,
						"GAME_NEW_MIN_NUM": 5,
						"MATCH_MIN_NUM": 45,
						"TEAM_SIZE": 80,
					},
				],
			],
			"MAP_RANGE": (-20000, -20000, 20000, 20000),
			"MAP_UI_INFO": 700,
			"MIN_Y": -2000.0,
			"NAME": "大逃杀",
			"PREPARE_TIME": 80,
			"PRE_LOAD_ASSET": ["character/dataosha_male/male.gim", "character/dataosha_male/male_hit.gim", "character/dataosha_female/female.gim", "character/dataosha_female/female_hit.gim"],
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [4],
			},
			"VIEW_RANGE": 4000,
			"WEATHER_CONTROL":
			{
				"WEATHER_CONTROL_RANK": 2,
				"WEATHER_CONTROL_ZOMBIE": 1,
			},
		},
	},
	701:
	{
		"type": "BattleGroundTutorialMap",
		"value":
		{
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"BATTLE_GROUND_PARAM": 701,
			"CAN_REBORN": True,
			"DETOUR_RANGE": 4000,
			"GAME_BT": "dtsTutorial/stages.xml",
			"HINTMAXDISTANCE": 80,
			"LEVEL_PATH": "data_level_701.py",
			"MAP_RANGE": (-20000, -20000, 20000, 20000),
			"MAP_UI_INFO": 700,
			"NAME": "大逃杀教学",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [3],
			},
			"UI_TYPE": 1,
			"VIEW_RANGE": 4000,
		},
	},
	702:
	{
		"type": "BattleGroundCustomMap",
		"value":
		{
			"AUDIO_EVENT_PATH": "tps/amb_dts/amb_day",
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"BATTLE_GROUND_PARAM": 799,
			"DETOUR_RANGE": 4000,
			"IS_PUBLISH": True,
			"JOIN_TIME_LIMIT": 1.17,
			"LEVEL_PATH": "data_level_700.py",
			"MAP_MODE_PARAM":
			[
				[
					1,
					{
						"MATCH_MIN_NUM": 45,
						"TEAM_SIZE": 140,
					},
				],
				[
					2,
					{
						"MATCH_MIN_NUM": 48,
						"TEAM_SIZE": 80,
					},
				],
				[
					4,
					{
						"MATCH_MIN_NUM": 48,
						"TEAM_SIZE": 80,
					},
				],
				[
					5,
					{
						"MATCH_MIN_NUM": 45,
						"TEAM_SIZE": 80,
					},
				],
			],
			"MAP_RANGE": (-20000, -20000, 20000, 20000),
			"MAP_UI_INFO": 700,
			"MIN_Y": -2000.0,
			"NAME": "大逃杀",
			"PREPARE_TIME": 80,
			"PRE_LOAD_ASSET": ["character/dataosha_male/male.gim", "character/dataosha_male/male_hit.gim", "character/dataosha_female/female.gim", "character/dataosha_female/female_hit.gim"],
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [4],
			},
			"VIEW_RANGE": 4000,
			"WEATHER_CONTROL":
			{
				"WEATHER_CONTROL_RANK": 5,
				"WEATHER_CONTROL_ZOMBIE": 5,
			},
		},
	},
	703:
	{
		"type": "BattleGroundMap",
		"value":
		{
			"AUDIO_EVENT_PATH": "tps/amb_dts/amb_day",
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"BATTLE_GROUND_PARAM": 799,
			"DETOUR_RANGE": 4000,
			"IS_PUBLISH": True,
			"JOIN_TIME_LIMIT": 1.17,
			"LEVEL_PATH": "data_level_700.py",
			"MAP_MODE_PARAM":
			[
				[
					1,
					{
						"GOLD_NUM": 4,
						"GOLD_RATIO_PARAM":
						[
							{
								"GOLD_PEOPLE_NUM": 91,
							},
							{
								"GOLD_PEOPLE_NUM": 71,
								"GOLD_RATIO": 0.1,
							},
							{
								"GOLD_PEOPLE_NUM": 51,
								"GOLD_RATIO": 0.2,
							},
							{
								"GOLD_PEOPLE_NUM": 41,
								"GOLD_RATIO": 0.25,
							},
							{
								"GOLD_PEOPLE_NUM": 31,
								"GOLD_RATIO": 0.3,
							},
							{
								"GOLD_PEOPLE_NUM": 21,
								"GOLD_RATIO": 0.35,
							},
							{
								"GOLD_PEOPLE_NUM": 11,
								"GOLD_RATIO": 0.4,
							},
							{
								"GOLD_PEOPLE_NUM": 6,
								"GOLD_RATIO": 0.45,
							},
							{
								"GOLD_PEOPLE_NUM": 3,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 2,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_RATIO": 1.0,
							},
						],
						"MATCH_MIN_NUM": 60,
						"TEAM_SIZE": 120,
					},
				],
				[
					2,
					{
						"GOLD_NUM": 10,
						"GOLD_RATIO_PARAM":
						[
							{
								"GOLD_PEOPLE_NUM": 46,
							},
							{
								"GOLD_PEOPLE_NUM": 36,
								"GOLD_RATIO": 0.25,
							},
							{
								"GOLD_PEOPLE_NUM": 26,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 21,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 16,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 11,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 6,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 3,
								"GOLD_RATIO": 0.7,
							},
							{
								"GOLD_PEOPLE_NUM": 2,
								"GOLD_RATIO": 0.7,
							},
							{
								"GOLD_RATIO": 1.0,
							},
						],
						"MATCH_MIN_NUM": 48,
						"TEAM_SIZE": 60,
					},
				],
				[
					4,
					{
						"GOLD_NUM": 10,
						"GOLD_RATIO_PARAM":
						[
							{
								"GOLD_PEOPLE_NUM": 46,
							},
							{
								"GOLD_PEOPLE_NUM": 36,
								"GOLD_RATIO": 0.25,
							},
							{
								"GOLD_PEOPLE_NUM": 26,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 21,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 16,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 11,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 6,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 3,
								"GOLD_RATIO": 0.7,
							},
							{
								"GOLD_PEOPLE_NUM": 2,
								"GOLD_RATIO": 0.7,
							},
							{
								"GOLD_RATIO": 1.0,
							},
						],
						"MATCH_MIN_NUM": 48,
						"TEAM_SIZE": 60,
					},
				],
				[
					5,
					{
						"GOLD_NUM": 10,
						"GOLD_RATIO_PARAM":
						[
							{
								"GOLD_PEOPLE_NUM": 61,
							},
							{
								"GOLD_PEOPLE_NUM": 46,
								"GOLD_RATIO": 0.25,
							},
							{
								"GOLD_PEOPLE_NUM": 31,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 21,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 16,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 11,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 6,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 3,
								"GOLD_RATIO": 0.7,
							},
							{
								"GOLD_PEOPLE_NUM": 2,
								"GOLD_RATIO": 0.7,
							},
							{
								"GOLD_RATIO": 1.0,
							},
						],
						"MATCH_MIN_NUM": 60,
						"TEAM_SIZE": 80,
					},
				],
			],
			"MAP_RANGE": (-20000, -20000, 20000, 20000),
			"MAP_UI_INFO": 700,
			"MIN_Y": -2000.0,
			"NAME": "大逃杀-金币竞技场",
			"PREPARE_TIME": 80,
			"PRE_LOAD_ASSET": ["character/dataosha_male/male.gim", "character/dataosha_male/male_hit.gim", "character/dataosha_female/female.gim", "character/dataosha_female/female_hit.gim"],
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [4],
			},
			"VIEW_RANGE": 4000,
			"WEATHER_CONTROL":
			{
				"WEATHER_CONTROL_RANK": 2,
				"WEATHER_CONTROL_ZOMBIE": 1,
			},
		},
	},
	704:
	{
		"type": "BattleGroundQuickModeMap",
		"value":
		{
			"AUDIO_EVENT_PATH": "tps/amb_dts/amb_day",
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"BATTLE_GROUND_PARAM": 704,
			"DETOUR_RANGE": 4000,
			"IS_PUBLISH": True,
			"JOIN_TIME_LIMIT": 0.3,
			"LEVEL_PATH": "data_level_700.py",
			"MAP_MODE_PARAM":
			[
				[
					1,
					{
						"MATCH_MIN_NUM": 20,
						"TEAM_SIZE": 40,
					},
				],
			],
			"MAP_RANGE": (-20000, -20000, 20000, 20000),
			"MAP_UI_INFO": 700,
			"MIN_Y": -2000.0,
			"NAME": "大逃杀速战速决",
			"PREPARE_TIME": 30,
			"PRE_LOAD_ASSET": ["character/dataosha_male/male.gim", "character/dataosha_male/male_hit.gim", "character/dataosha_female/female.gim", "character/dataosha_female/female_hit.gim"],
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [4],
			},
			"VIEW_RANGE": 4000,
			"WEATHER_CONTROL":
			{
				"WEATHER_CONTROL_RANK": 2,
				"WEATHER_CONTROL_ZOMBIE": 1,
			},
		},
	},
	705:
	{
		"type": "BattleGroundChallengeCupMap",
		"value":
		{
			"AUDIO_EVENT_PATH": "tps/amb_dts/amb_day",
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"BATTLE_GROUND_PARAM": 705,
			"DETOUR_RANGE": 4000,
			"IS_PUBLISH": True,
			"JOIN_TIME_LIMIT": 0.83333,
			"LEVEL_PATH": "data_level_700.py",
			"MAP_MODE_PARAM":
			[
				[
					1,
					{
						"MATCH_MIN_NUM": 45,
						"TEAM_SIZE": 140,
					},
				],
				[
					2,
					{
						"MATCH_MIN_NUM": 48,
						"TEAM_SIZE": 80,
					},
				],
				[
					4,
					{
						"MATCH_MIN_NUM": 48,
						"TEAM_SIZE": 80,
					},
				],
				[
					5,
					{
						"MATCH_MIN_NUM": 45,
						"TEAM_SIZE": 80,
					},
				],
			],
			"MAP_RANGE": (-20000, -20000, 20000, 20000),
			"MAP_UI_INFO": 700,
			"MIN_Y": -2000.0,
			"NAME": "大逃杀-擂台赛",
			"PREPARE_TIME": 60,
			"PRE_LOAD_ASSET": ["character/dataosha_male/male.gim", "character/dataosha_male/male_hit.gim", "character/dataosha_female/female.gim", "character/dataosha_female/female_hit.gim"],
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [4],
			},
			"VIEW_RANGE": 4000,
			"WEATHER_CONTROL":
			{
				"WEATHER_CONTROL_RANK": 5,
				"WEATHER_CONTROL_ZOMBIE": 5,
			},
		},
	},
	800:
	{
		"type": "BattleGroundMap",
		"value":
		{
			"AUDIO_EVENT_PATH": "tps/amb_dts/amb_day",
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"BATTLE_GROUND_PARAM": 899,
			"DETOUR_RANGE": 4000,
			"IS_PUBLISH": True,
			"JOIN_TIME_LIMIT": 1.17,
			"LEVEL_PATH": "data_level_800.py",
			"MAP_BOT_INFO": [800, 8001, 8002],
			"MAP_MODE_PARAM":
			[
				[
					1,
					{
						"GAME_BOT_MAX_NUM": 30,
						"GAME_BOT_MIN_NUM": 10,
						"GAME_NEW_MAX_NUM": 1,
						"GAME_NEW_MIN_NUM": 1,
						"GOLD_NUM": 1,
						"GOLD_RATIO_PARAM": [],
						"MATCH_MIN_NUM": 100,
						"TEAM_SIZE": 300,
					},
				],
				[
					2,
					{
						"GAME_BOT_MAX_NUM": 12,
						"GAME_BOT_MIN_NUM": 10,
						"GAME_NEW_MAX_NUM": 2,
						"GAME_NEW_MIN_NUM": 2,
						"GOLD_NUM": 1,
						"GOLD_RATIO_PARAM": [],
						"MATCH_MIN_NUM": 60,
						"TEAM_SIZE": 120,
					},
				],
				[
					4,
					{
						"GAME_BOT_MAX_NUM": 12,
						"GAME_BOT_MIN_NUM": 8,
						"GAME_NEW_MAX_NUM": 4,
						"GAME_NEW_MIN_NUM": 4,
						"GOLD_NUM": 1,
						"GOLD_RATIO_PARAM": [],
						"MATCH_MIN_NUM": 60,
						"TEAM_SIZE": 120,
					},
				],
				[
					5,
					{
						"GAME_BOT_MAX_NUM": 15,
						"GAME_BOT_MIN_NUM": 10,
						"GAME_NEW_MAX_NUM": 5,
						"GAME_NEW_MIN_NUM": 5,
						"GOLD_NUM": 1,
						"GOLD_RATIO_PARAM": [],
						"MATCH_MIN_NUM": 80,
						"TEAM_SIZE": 160,
					},
				],
			],
			"MAP_RANGE": (-20000, -20000, 20000, 20000),
			"MAP_UI_INFO": 800,
			"MIN_Y": -2000.0,
			"PREPARE_TIME": 80,
			"PRE_LOAD_ASSET": ["character/dataosha_male/male.gim", "character/dataosha_male/male_hit.gim", "character/dataosha_female/female.gim", "character/dataosha_female/female_hit.gim"],
			"RESOURCE_PATH": "dlc8k/xiutz8k",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [4],
			},
			"VIEW_RANGE": 4000,
			"WEATHER_CONTROL":
			{
				"DEFAULT_WEATHER_ID": 4,
				"WEATHER_CONTROL_RANK": 4,
				"WEATHER_CONTROL_ZOMBIE": 3,
			},
		},
	},
	802:
	{
		"type": "BattleGroundCustomMap",
		"value":
		{
			"AUDIO_EVENT_PATH": "tps/amb_dts/amb_day",
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"BATTLE_GROUND_PARAM": 899,
			"DETOUR_RANGE": 4000,
			"IS_PUBLISH": True,
			"JOIN_TIME_LIMIT": 1.17,
			"LEVEL_PATH": "data_level_800.py",
			"MAP_MODE_PARAM":
			[
				[
					1,
					{
						"MATCH_MIN_NUM": 100,
						"TEAM_SIZE": 320,
					},
				],
				[
					2,
					{
						"MATCH_MIN_NUM": 100,
						"TEAM_SIZE": 140,
					},
				],
				[
					4,
					{
						"MATCH_MIN_NUM": 100,
						"TEAM_SIZE": 140,
					},
				],
				[
					5,
					{
						"MATCH_MIN_NUM": 100,
						"TEAM_SIZE": 140,
					},
				],
			],
			"MAP_RANGE": (-20000, -20000, 20000, 20000),
			"MAP_UI_INFO": 800,
			"MIN_Y": -2000.0,
			"PREPARE_TIME": 80,
			"PRE_LOAD_ASSET": ["character/dataosha_male/male.gim", "character/dataosha_male/male_hit.gim", "character/dataosha_female/female.gim", "character/dataosha_female/female_hit.gim"],
			"RESOURCE_PATH": "dlc8k/xiutz8k",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [4],
			},
			"VIEW_RANGE": 4000,
			"WEATHER_CONTROL":
			{
				"DEFAULT_WEATHER_ID": 4,
				"WEATHER_CONTROL_RANK": 6,
				"WEATHER_CONTROL_ZOMBIE": 6,
			},
		},
	},
	803:
	{
		"type": "BattleGroundMap",
		"value":
		{
			"AUDIO_EVENT_PATH": "tps/amb_dts/amb_day",
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"BATTLE_GROUND_PARAM": 899,
			"DETOUR_RANGE": 4000,
			"IS_PUBLISH": True,
			"JOIN_TIME_LIMIT": 1.17,
			"LEVEL_PATH": "data_level_800.py",
			"MAP_MODE_PARAM":
			[
				[
					1,
					{
						"GOLD_NUM": 10,
						"GOLD_RATIO_PARAM":
						[
							{
								"GOLD_PEOPLE_NUM": 256,
							},
							{
								"GOLD_PEOPLE_NUM": 226,
								"GOLD_RATIO": 0.05,
							},
							{
								"GOLD_PEOPLE_NUM": 196,
								"GOLD_RATIO": 0.15,
							},
							{
								"GOLD_PEOPLE_NUM": 166,
								"GOLD_RATIO": 0.25,
							},
							{
								"GOLD_PEOPLE_NUM": 141,
								"GOLD_RATIO": 0.35,
							},
							{
								"GOLD_PEOPLE_NUM": 91,
								"GOLD_RATIO": 0.45,
							},
							{
								"GOLD_PEOPLE_NUM": 51,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 21,
								"GOLD_RATIO": 0.55,
							},
							{
								"GOLD_PEOPLE_NUM": 11,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 7,
								"GOLD_RATIO": 0.65,
							},
							{
								"GOLD_PEOPLE_NUM": 4,
								"GOLD_RATIO": 0.7,
							},
							{
								"GOLD_PEOPLE_NUM": 2,
								"GOLD_RATIO": 0.75,
							},
							{
								"GOLD_RATIO": 1.0,
							},
						],
						"MATCH_MIN_NUM": 100,
						"TEAM_SIZE": 300,
					},
				],
				[
					2,
					{
						"GOLD_NUM": 10,
						"GOLD_RATIO_PARAM":
						[
							{
								"GOLD_PEOPLE_NUM": 91,
							},
							{
								"GOLD_PEOPLE_NUM": 61,
								"GOLD_RATIO": 0.25,
							},
							{
								"GOLD_PEOPLE_NUM": 51,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 41,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 31,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 21,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 11,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 6,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 3,
								"GOLD_RATIO": 0.7,
							},
							{
								"GOLD_PEOPLE_NUM": 2,
								"GOLD_RATIO": 0.7,
							},
							{
								"GOLD_RATIO": 1.0,
							},
						],
						"MATCH_MIN_NUM": 100,
						"TEAM_SIZE": 120,
					},
				],
				[
					4,
					{
						"GOLD_NUM": 10,
						"GOLD_RATIO_PARAM":
						[
							{
								"GOLD_PEOPLE_NUM": 91,
							},
							{
								"GOLD_PEOPLE_NUM": 61,
								"GOLD_RATIO": 0.25,
							},
							{
								"GOLD_PEOPLE_NUM": 51,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 41,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 31,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 21,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 11,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 6,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 3,
								"GOLD_RATIO": 0.7,
							},
							{
								"GOLD_PEOPLE_NUM": 2,
								"GOLD_RATIO": 0.7,
							},
							{
								"GOLD_RATIO": 1.0,
							},
						],
						"MATCH_MIN_NUM": 100,
						"TEAM_SIZE": 120,
					},
				],
				[
					5,
					{
						"GOLD_NUM": 10,
						"GOLD_RATIO_PARAM":
						[
							{
								"GOLD_PEOPLE_NUM": 91,
							},
							{
								"GOLD_PEOPLE_NUM": 61,
								"GOLD_RATIO": 0.25,
							},
							{
								"GOLD_PEOPLE_NUM": 51,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 41,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 31,
								"GOLD_RATIO": 0.5,
							},
							{
								"GOLD_PEOPLE_NUM": 21,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 11,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 6,
								"GOLD_RATIO": 0.6,
							},
							{
								"GOLD_PEOPLE_NUM": 3,
								"GOLD_RATIO": 0.7,
							},
							{
								"GOLD_PEOPLE_NUM": 2,
								"GOLD_RATIO": 0.7,
							},
							{
								"GOLD_RATIO": 1.0,
							},
						],
						"MATCH_MIN_NUM": 100,
						"TEAM_SIZE": 120,
					},
				],
			],
			"MAP_RANGE": (-20000, -20000, 20000, 20000),
			"MAP_UI_INFO": 800,
			"MIN_Y": -2000.0,
			"NAME": "金币竞技场-无畏峡湾",
			"PREPARE_TIME": 80,
			"PRE_LOAD_ASSET": ["character/dataosha_male/male.gim", "character/dataosha_male/male_hit.gim", "character/dataosha_female/female.gim", "character/dataosha_female/female_hit.gim"],
			"RESOURCE_PATH": "dlc8k/xiutz8k",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [4],
			},
			"VIEW_RANGE": 4000,
			"WEATHER_CONTROL":
			{
				"DEFAULT_WEATHER_ID": 4,
				"WEATHER_CONTROL_RANK": 4,
				"WEATHER_CONTROL_ZOMBIE": 3,
			},
		},
	},
	804:
	{
		"type": "BattleGroundQuickModeMap",
		"value":
		{
			"AUDIO_EVENT_PATH": "tps/amb_dts/amb_day",
			"BAN_RESTORE_HP": True,
			"BAN_RESTORE_SHIELD": True,
			"BATTLE_GROUND_PARAM": 804,
			"DETOUR_RANGE": 4000,
			"IS_PUBLISH": True,
			"JOIN_TIME_LIMIT": 0.3,
			"LEVEL_PATH": "data_level_800.py",
			"MAP_BOT_INFO": [804, 8041, 8042],
			"MAP_MODE_PARAM":
			[
				[
					1,
					{
						"MATCH_MIN_NUM": 20,
						"TEAM_SIZE": 40,
					},
				],
			],
			"MAP_RANGE": (-20000, -20000, 20000, 20000),
			"MAP_UI_INFO": 800,
			"MIN_Y": -2000.0,
			"NAME": "大逃杀8K-速战速决",
			"PREPARE_TIME": 40,
			"PRE_LOAD_ASSET": ["character/dataosha_male/male.gim", "character/dataosha_male/male_hit.gim", "character/dataosha_female/female.gim", "character/dataosha_female/female_hit.gim"],
			"RESOURCE_PATH": "dlc8k/xiutz8k",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [0],
				"SHARE_IDS": [4],
			},
			"VIEW_RANGE": 4000,
			"WEATHER_CONTROL":
			{
				"DEFAULT_WEATHER_ID": 4,
				"WEATHER_CONTROL_RANK": 4,
				"WEATHER_CONTROL_ZOMBIE": 3,
			},
		},
	},
	1001:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/newcomer/levels/newcomer.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1000,
			"LEVEL_PATH": "data_level_1001.py",
			"NAME": "新游戏指引副本-初号机000",
			"PRE_LOAD_ASSET": ["item/yz_bal_door01/yz_bal_door01.gim", "weapon/m4a1/m4a1.gim", "character/monsters/john_connor/john_connor.gim", "character/monsters/john_connor/john_connor_hit.gim", "character/monsters/t505/t505.gim", "character/monsters/t505/t505_hit.gim", "character/terminator_final/terminator_final_body_m4a1.gim", "character/monsters/putongshibing/putongshibing.gim", "character/monsters/putongshibing/putongshibing_hit.gim", "character/monsters/t666/t666.gim", "character/monsters/t666/t666_hit.gim", "vehicle/crusher_xiaoguai/hit.gim", "vehicle/crusher/baozha.gim", "character/camera/camera.gim", "character/monsters/jixiezhanshi/jixiezhanshi.gim", "character/monsters/jixiezhanshi/jixiezhanshi_hit.gim", "weapon/paodan/paodan.gim", "weapon/sg_m870/sg_m870.gim"],
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz_rookie",
			"ROAD_FILE": "roads/data_level_1001.roads",
			"SHARE_INFO": {},
		},
	},
	1024:
	{
		"type": "DungeonMap",
		"value":
		{
			"GAME_BT": "planes/1024/stages.xml",
			"HIDE_PLAYER": True,
			"IS_HIGH_SPEED": True,
			"LEVEL_PATH": "data_level_1024.py",
			"LOADING_BG": "ui/images/loading/bg_loading_irontown.png",
			"MONSTER_LEVEL_MULTI_FACTOR": 0.0,
			"NAME": "载具追击战",
			"REBORN_TIME": 20.0,
			"RESET_VEHICLE_ON_BLOCK": True,
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1024.roads",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
			"VIEW_RANGE": 4000,
		},
	},
	1025:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1025/stages.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_1025.py",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "基本剧情任务",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1026:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1026/stages.xml",
			"LEVEL_PATH": "data_level_1026.py",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "基本防守任务",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/baoljq_un",
			"SHARE_INFO": {},
			"UI_TYPE": 2,
		},
	},
	1027:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1027/stages.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_1027.py",
			"LOADING_BG": "ui/images/loading/bg_loading_slums.png",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "基本护送任务",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 2,
		},
	},
	1028:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1028/stages.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 600,
			"LEVEL_PATH": "data_level_1028.py",
			"LOADING_BG": "ui/images/loading/bg_loading_05.png",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "基本剧情任务",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1029:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1029/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 600,
			"LEVEL_PATH": "data_level_1029.py",
			"LOADING_BG": "ui/images/loading/bg_loading_05.png",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "抢劫任务",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 2,
		},
	},
	1030:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1030/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1000,
			"LEVEL_PATH": "data_level_1030.py",
			"MONSTER_LEVEL_ADD_FACTOR": 10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "基本护送任务",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1031:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1031/stages.xml",
			"LEVEL_PATH": "data_level_1031.py",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "清理主干道",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1032:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1032/stages.xml",
			"LEVEL_PATH": "data_level_1032.py",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "狙击防守",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1033:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1033/stages.xml",
			"LEVEL_PATH": "data_level_1033.py",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "搏击俱乐部",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1034:
	{
		"type": "DungeonMap",
		"value":
		{
			"GAME_BT": "planes/1034/stages.xml",
			"HIDE_PLAYER": True,
			"IS_HIGH_SPEED": True,
			"LEVEL_PATH": "data_level_1034.py",
			"LOADING_BG": "ui/images/loading/bg_loading_irontown.png",
			"MONSTER_LEVEL_MULTI_FACTOR": 0.0,
			"NAME": "载具追击战",
			"REBORN_TIME": 20.0,
			"RESET_VEHICLE_ON_BLOCK": True,
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1034.roads",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
			"VIEW_RANGE": 4000,
		},
	},
	1035:
	{
		"type": "DungeonMap",
		"value":
		{
			"GAME_BT": "planes/1035/stages.xml",
			"HIDE_PLAYER": True,
			"IS_HIGH_SPEED": True,
			"LEVEL_PATH": "data_level_1035.py",
			"LOADING_BG": "ui/images/loading/bg_loading_irontown.png",
			"MONSTER_LEVEL_MULTI_FACTOR": 0.0,
			"NAME": "载具追击战",
			"REBORN_TIME": 20.0,
			"RESET_VEHICLE_ON_BLOCK": True,
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
			"VIEW_RANGE": 4000,
		},
	},
	1036:
	{
		"type": "DungeonMap",
		"value":
		{
			"GAME_BT": "planes/1036/stages.xml",
			"HIDE_PLAYER": True,
			"IS_HIGH_SPEED": True,
			"LEVEL_PATH": "data_level_1036.py",
			"LOADING_BG": "ui/images/loading/bg_loading_irontown.png",
			"MONSTER_LEVEL_MULTI_FACTOR": 0.0,
			"NAME": "载具追击战",
			"REBORN_TIME": 20.0,
			"RESET_VEHICLE_ON_BLOCK": True,
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
			"VIEW_RANGE": 4000,
		},
	},
	1124:
	{
		"type": "DungeonMap",
		"value":
		{
			"GAME_BT": "planes/1124/stages.xml",
			"HIDE_PLAYER": True,
			"IS_HIGH_SPEED": True,
			"LEVEL_PATH": "data_level_1124.py",
			"LOADING_BG": "ui/images/loading/bg_loading_irontown.png",
			"MONSTER_LEVEL_MULTI_FACTOR": 0.0,
			"NAME": "载具追击战",
			"PLANE_AREA_ID": 1124,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 20.0,
			"RESET_VEHICLE_ON_BLOCK": True,
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1024.roads",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
			"VIEW_RANGE": 4000,
		},
	},
	1125:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1125/stages.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_1125.py",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "黑色星期四-主线",
			"PLANE_AREA_ID": 1125,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1127:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1027/stages_main.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_1127.py",
			"LOADING_BG": "ui/images/loading/bg_loading_slums.png",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "冲出康普顿-主线",
			"PLANE_AREA_ID": 1127,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 2,
		},
	},
	1129:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1129/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 600,
			"LEVEL_PATH": "data_level_1129.py",
			"LOADING_BG": "ui/images/loading/bg_loading_05.png",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "大劫案-主线",
			"PLANE_AREA_ID": 1129,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 2,
		},
	},
	1400:
	{
		"type": "TimeTrialRacingMap",
		"value":
		{
			"CLIP_RES": "tps/ui/ui_combo",
			"COMBOS_TRIGGER_CLIP": [50, 100, 200, 300, 400, 500, 600, 700],
			"COMBO_POINT_THRESH_VALUE": 2,
			"COMBO_SHOW_NUMBER": 5,
			"ENABLE_VEHICLE_AWARD": True,
			"FINISH_LINE_ID": 9008,
			"FORBID_DRIVE": True,
			"GAME_BT": "planes/1400/stages.xml",
			"IS_HIGH_SPEED": True,
			"LEVEL_PATH": "data_level_1400.py",
			"LOADING_BG": "ui/images/loading/bg_loading_irontown.png",
			"MAX_RACER_NUMBER": 1,
			"NAME": "夺命时速",
			"RACE_LINE_ID": 10001,
			"RACE_ROUND": 5,
			"REBORN_TIME": 10.0,
			"RESET_VEHICLE_ON_BLOCK": True,
			"RESOURCE_PATH": "scene/track",
			"ROAD_FILE": "roads/data_level_400.roads",
			"SHARE_INFO": {},
			"START_LINE_ID": 9000,
			"VEHICLE_SPEED_BUFF": 50,
			"VIEW_RANGE": 4000,
		},
	},
	1500:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1500/stages.xml",
			"LEVEL_PATH": "data_level_1500.py",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "军团战争",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/legion_test",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1501:
	{
		"type": "LegionWarMap",
		"value":
		{
			"BAN_SKILL": [1, 3],
			"FORBID_DRIVE": True,
			"GAME_BT": "legionWar/stages.xml",
			"LEVEL_PATH": "data_level_1501.py",
			"LOADING_BG": "ui/images/loading/bg_loading_test.png",
			"NAME": "军团战",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/legion_3",
			"ROBOT_AI_CAMP_1": [[10002, "robot_10002.xml"], [10003, "robot_10003.xml"], [10005, "robot_10002.xml"], [10006, "robot_10003.xml"]],
			"ROBOT_AI_CAMP_2": [[10002, "robot_10002_b1.xml"], [10003, "robot_10003_b1.xml"], [10005, "robot_10002_b1.xml"], [10006, "robot_10003_b1.xml"]],
			"SHARE_INFO": {},
		},
	},
	1502:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1502/stages.xml",
			"LEVEL_PATH": "data_level_1502.py",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "进攻无人领地",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1503:
	{
		"type": "LegionWarMap",
		"value":
		{
			"BAN_SKILL": [1, 3],
			"FORBID_DRIVE": True,
			"GAME_BT": "legionWar/stages.xml",
			"LEVEL_PATH": "data_level_1503.py",
			"LOADING_BG": "ui/images/loading/bg_loading_02.png",
			"NAME": "军团战争",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/pvp_legionwar",
			"ROBOT_AI_CAMP_1": [[10002, "robot_10002.xml"], [10003, "robot_10003.xml"], [10005, "robot_10002.xml"], [10006, "robot_10003.xml"]],
			"ROBOT_AI_CAMP_2": [[10002, "robot_10002_b1.xml"], [10003, "robot_10003_b1.xml"], [10005, "robot_10002_b1.xml"], [10006, "robot_10003_b1.xml"]],
			"SHARE_INFO":
			{
				"LEVEL_VALUES": [2, 10],
				"SHARE_IDS": [1, 2],
			},
		},
	},
	1504:
	{
		"type": "LegionDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1504/stages.xml",
			"LEVEL_PATH": "data_level_1504.py",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "进攻无人领地-2级",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1505:
	{
		"type": "LegionDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1504/stages.xml",
			"LEVEL_PATH": "data_level_1505.py",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "进攻无人领地-3级",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1506:
	{
		"type": "LegionDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1504/stages.xml",
			"LEVEL_PATH": "data_level_1506.py",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "进攻无人领地-4级",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1526:
	{
		"type": "LigeanceSourceMap",
		"value":
		{
			"CAMP_RELATION": 1,
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "planes/1527/stages.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_1526.py",
			"LOADING_BG": "ui/images/loading/bg_loading_slums.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 10,
			"MAX_TEAM_CREATE": 10,
			"MIN_TEAM_CREATE": 1,
			"MONSTER_LEVEL_ADD_FACTOR": 10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "军团护送货车",
			"REBORN_TIME": 20.0,
			"RESET_VEHICLE_ON_BLOCK": True,
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO": {},
			"UI_TYPE": 2,
		},
	},
	1527:
	{
		"type": "LigeanceSourceMap",
		"value":
		{
			"CAMP_RELATION": 1,
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "planes/1527/stages.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_1527.py",
			"LOADING_BG": "ui/images/loading/bg_loading_slums.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 10,
			"MAX_TEAM_CREATE": 10,
			"MIN_TEAM_CREATE": 1,
			"MONSTER_LEVEL_ADD_FACTOR": 10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "军团护送货车",
			"REBORN_TIME": 20.0,
			"RESET_VEHICLE_ON_BLOCK": True,
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO": {},
			"UI_TYPE": 2,
		},
	},
	1528:
	{
		"type": "LigeanceSourceMap",
		"value":
		{
			"CAMP_RELATION": 1,
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "planes/1527/stages.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_1528.py",
			"LOADING_BG": "ui/images/loading/bg_loading_slums.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 10,
			"MAX_TEAM_CREATE": 10,
			"MIN_TEAM_CREATE": 1,
			"MONSTER_LEVEL_ADD_FACTOR": 10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "军团护送货车",
			"REBORN_TIME": 20.0,
			"RESET_VEHICLE_ON_BLOCK": True,
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO": {},
			"UI_TYPE": 2,
		},
	},
	1529:
	{
		"type": "LigeanceSourceMap",
		"value":
		{
			"CAMP_RELATION": 1,
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "planes/1527/stages.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_1529.py",
			"LOADING_BG": "ui/images/loading/bg_loading_slums.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 10,
			"MAX_TEAM_CREATE": 10,
			"MIN_TEAM_CREATE": 1,
			"MONSTER_LEVEL_ADD_FACTOR": 10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "军团护送货车",
			"REBORN_TIME": 20.0,
			"RESET_VEHICLE_ON_BLOCK": True,
			"RESOURCE_PATH": "scene/xiutz",
			"ROAD_FILE": "roads/data_level_1.roads",
			"SHARE_INFO": {},
			"UI_TYPE": 2,
		},
	},
	1600:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "planes/1600/stages.xml",
			"LEVEL_PATH": "data_level_1600.py",
			"MONSTER_LEVEL_ADD_FACTOR": -10.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "家园入侵",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/test_home",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1700:
	{
		"type": "LegionDefendMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "planes/1700/stages.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_1700.py",
			"LOADING_BG": "ui/images/loading/bg_loading_slums.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 999,
			"MIN_LEVEL": 1,
			"MONSTER_LEVEL_ADD_FACTOR": -3.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "军团守护",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1701:
	{
		"type": "LegionDefendMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "planes/1701/stages.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_1701.py",
			"LOADING_BG": "ui/images/loading/bg_loading_slums.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 999,
			"MIN_LEVEL": 1,
			"MONSTER_LEVEL_ADD_FACTOR": -3.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "军团守护",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1702:
	{
		"type": "LegionDefendMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "planes/1702/stages.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_1700.py",
			"LOADING_BG": "ui/images/loading/bg_loading_slums.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 999,
			"MIN_LEVEL": 1,
			"MONSTER_LEVEL_ADD_FACTOR": -3.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "军团守护",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	1703:
	{
		"type": "LegionDefendMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "planes/1703/stages.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_1700.py",
			"LOADING_BG": "ui/images/loading/bg_loading_slums.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 999,
			"MIN_LEVEL": 1,
			"MONSTER_LEVEL_ADD_FACTOR": -3.0,
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"NAME": "军团守护",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	2001:
	{
		"type": "DungeonMap",
		"value":
		{
			"GAME_BT": "daze.xml",
			"LEVEL_PATH": "data_level_2001.py",
			"NAME": "测试场景",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz_test",
			"SHARE_INFO": {},
		},
	},
	2002:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "MPVE/levels/mpve3.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_2002.py",
			"NAME": "组队副本3",
			"OPEN_GRADE_RESULT": True,
			"OPEN_GROWTH": True,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/zymj002_test",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	2003:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1000,
			"LEVEL_PATH": "data_level_2003.py",
			"NAME": "EVA",
			"PRE_LOAD_ASSET": ["item/yz_bal_door01/yz_bal_door01.gim", "weapon/m4a1/m4a1.gim", "character/monsters/john_connor/john_connor.gim", "character/monsters/john_connor/john_connor_hit.gim", "character/monsters/t505/t505.gim", "character/monsters/t505/t505_hit.gim", "character/terminator_final/terminator_final_body_m4a1.gim", "character/monsters/putongshibing/putongshibing.gim", "character/monsters/putongshibing/putongshibing_hit.gim", "character/monsters/t666/t666.gim", "character/monsters/t666/t666_hit.gim", "vehicle/crusher_xiaoguai/hit.gim", "vehicle/crusher/baozha.gim", "character/camera/camera.gim", "character/monsters/jixiezhanshi/jixiezhanshi.gim", "character/monsters/jixiezhanshi/jixiezhanshi_hit.gim", "weapon/paodan/paodan.gim", "weapon/sg_m870/sg_m870.gim"],
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz_rookie_test",
			"ROAD_FILE": "roads/data_level_1001.roads",
			"SHARE_INFO": {},
		},
	},
	3000:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 2000.0,
			"GAME_BT": "RandomTask/pve1/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3000.py",
			"LIFE_TIME": 2000.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 8,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "荒野多人事件1",
			"PLANE_AREA_ID": 170000,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3001:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 2000.0,
			"GAME_BT": "RandomTask/pve2/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3001.py",
			"LIFE_TIME": 2000.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 8,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "荒野多人事件2",
			"PLANE_AREA_ID": 170001,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"SHOW_BUILDINGS": True,
			"UI_TYPE": 3,
		},
	},
	3002:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 2000.0,
			"GAME_BT": "RandomTask/pve3/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3002.py",
			"LIFE_TIME": 2000.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 8,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "荒野多人事件3",
			"PLANE_AREA_ID": 170002,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"SHOW_BUILDINGS": True,
			"UI_TYPE": 3,
		},
	},
	3003:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"Forbid_TIME": 2000.0,
			"GAME_BT": "RandomTask/pve4/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3003.py",
			"LIFE_TIME": 2000.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 8,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "荒野多人事件4",
			"PLANE_AREA_ID": 170003,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3010:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 1200.0,
			"GAME_BT": "RandomTask/boss1/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3010.py",
			"LIFE_TIME": 1200.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 8,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "荒野boss1",
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/zymj001",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3011:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 1200.0,
			"GAME_BT": "RandomTask/boss2/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3011.py",
			"LIFE_TIME": 1200.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 8,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "荒野boss2",
			"PLANE_AREA_ID": 170011,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3012:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 1200.0,
			"GAME_BT": "RandomTask/boss3/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3012.py",
			"LIFE_TIME": 1200.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 8,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "荒野boss3",
			"PLANE_AREA_ID": 170012,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3013:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 1200.0,
			"GAME_BT": "RandomTask/boss4/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3013.py",
			"LIFE_TIME": 1200.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 8,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "荒野boss4",
			"PLANE_AREA_ID": 170013,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3014:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 1200.0,
			"GAME_BT": "RandomTask/boss4/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3014.py",
			"LIFE_TIME": 1200.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 8,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "荒野boss5",
			"PLANE_AREA_ID": 170014,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3020:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 700.0,
			"GAME_BT": "RandomTask/shuaguai1/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3020.py",
			"LIFE_TIME": 700.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 10,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "挂机刷怪事件1",
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3021:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 700.0,
			"GAME_BT": "RandomTask/shuaguai2/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3021.py",
			"LIFE_TIME": 700.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 10,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "挂机刷怪事件2",
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/zymj002",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3022:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 700.0,
			"GAME_BT": "RandomTask/shuaguai3/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3022.py",
			"LIFE_TIME": 700.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 10,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "挂机刷怪事件3",
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/baoljq_un",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3030:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 3600.0,
			"GAME_BT": "RandomTask/award/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3030.py",
			"LIFE_TIME": 3600.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 15,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "奖励事件",
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3031:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 3600.0,
			"GAME_BT": "RandomTask/award2/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3031.py",
			"LIFE_TIME": 3600.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 15,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "奖励事件2",
			"PLANE_AREA_ID": 170031,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3032:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 3600.0,
			"GAME_BT": "RandomTask/award3/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3032.py",
			"LIFE_TIME": 3600.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 15,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "奖励事件3",
			"PLANE_AREA_ID": 170032,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3040:
	{
		"type": "WildDungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"DEATH_TIMES_OUT": 3,
			"FORBID_DRIVE": True,
			"Forbid_TIME": 3600.0,
			"GAME_BT": "RandomTask/def/stages.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"IS_TEAM_CREATE": True,
			"LEVEL_PATH": "data_level_3040.py",
			"LIFE_TIME": 3600.0,
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"MAX_LEVEL": 45,
			"MAX_PLAYERS_NUM": 15,
			"MAX_TEAM_CREATE": 5,
			"MIN_LEVEL": 10,
			"MIN_TEAM_CREATE": 1,
			"NAME": "塔防事件",
			"PLANE_AREA_ID": 170032,
			"PLANE_MAP_ID": 1,
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/pvp_legionwar",
			"SHARE_INFO": {},
			"UI_TYPE": 3,
		},
	},
	3100:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "RandomTask/pve1/stages_2.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_3100.py",
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"NAME": "据点事件副本1",
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	3101:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "RandomTask/pve2/stages_2.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_3101.py",
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"NAME": "据点事件副本2",
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	3102:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"FORBID_DRIVE": True,
			"GAME_BT": "RandomTask/pve3/stages_2.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_3102.py",
			"LOADING_BG": "ui/images/loading/bg_loading_03.png",
			"NAME": "据点事件副本3",
			"REBORN_TIME": 8.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
		},
	},
	9000:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "MPVE/levels/mpve2.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_9000.py",
			"LOADING_BG": "ui/images/loading/bg_loading_oasis.png",
			"NAME": "测试场景-星空补给站",
			"OPEN_GRADE_RESULT": True,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xingkbjz",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
			"VIEW_RANGE": 2000,
		},
	},
	9001:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "MPVE/levels/mpve2.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_9001.py",
			"LOADING_BG": "ui/images/loading/bg_loading_oasis.png",
			"NAME": "测试场景-青瓦庭院",
			"OPEN_GRADE_RESULT": True,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/lijiang_dxjy",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
			"VIEW_RANGE": 2000,
		},
	},
	9002:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "MPVE/levels/mpve2.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_9002.py",
			"LOADING_BG": "ui/images/loading/bg_loading_oasis.png",
			"NAME": "测试场景-远洋黑金",
			"OPEN_GRADE_RESULT": True,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/krbpt",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
			"VIEW_RANGE": 2000,
		},
	},
	9003:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "daze.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_9003.py",
			"LOADING_BG": "ui/images/loading/bg_loading_oasis.png",
			"NAME": "测试场景-丽江古城",
			"OPEN_GRADE_RESULT": True,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/test",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
			"VIEW_RANGE": 2000,
		},
	},
	9004:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "daze.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_9004.py",
			"LOADING_BG": "ui/images/loading/bg_loading_oasis.png",
			"NAME": "测试场景-夺命街区",
			"OPEN_GRADE_RESULT": True,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz_test",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
			"VIEW_RANGE": 2000,
		},
	},
	9005:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "MPVE/levels/mpve2.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_9005.py",
			"LOADING_BG": "ui/images/loading/bg_loading_oasis.png",
			"NAME": "测试场景-南瓜乐园",
			"OPEN_GRADE_RESULT": True,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/ylc_henly",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
			"VIEW_RANGE": 2000,
		},
	},
	9006:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "MPVE/levels/mpve2.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_9006.py",
			"LOADING_BG": "ui/images/loading/bg_loading_oasis.png",
			"NAME": "测试场景-军团战",
			"OPEN_GRADE_RESULT": True,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/legion_3",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
			"VIEW_RANGE": 2000,
		},
	},
	9007:
	{
		"type": "DungeonMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "MPVE/levels/mpve2.xml",
			"HINTMAXDISTANCE": 1500,
			"HINTMAXIDLEDISTANCE": 1500,
			"LEVEL_PATH": "data_level_9007.py",
			"LOADING_BG": "ui/images/loading/bg_loading_oasis.png",
			"NAME": "测试场景-大逃杀准备区",
			"OPEN_GRADE_RESULT": True,
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/field",
			"SHARE_INFO": {},
			"UI_TYPE": 1,
			"VIEW_RANGE": 2000,
		},
	},
	10001:
	{
		"type": "DamijingMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/killzone/levels/10001.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_10001.py",
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"MONSTER_LEVEL_UPPER_LIMIT": 999,
			"NAME": "大秘境1",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"TOTAL_MONSTERS": 604,
			"UI_TYPE": 1,
		},
	},
	10002:
	{
		"type": "DamijingMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/killzone/levels/10002.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_10002.py",
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"MONSTER_LEVEL_UPPER_LIMIT": 999,
			"NAME": "大秘境2",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/zymj002",
			"SHARE_INFO": {},
			"TOTAL_MONSTERS": 619,
			"UI_TYPE": 1,
		},
	},
	10003:
	{
		"type": "DamijingMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/killzone/levels/10003.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_10003.py",
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"MONSTER_LEVEL_UPPER_LIMIT": 999,
			"NAME": "大秘境3",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"TOTAL_MONSTERS": 625,
			"UI_TYPE": 1,
		},
	},
	10004:
	{
		"type": "DamijingMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/killzone/levels/10004.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_10001.py",
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"MONSTER_LEVEL_UPPER_LIMIT": 999,
			"NAME": "大秘境4",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"TOTAL_MONSTERS": 628,
			"UI_TYPE": 1,
		},
	},
	10005:
	{
		"type": "DamijingMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/killzone/levels/10005.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_10002.py",
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"MONSTER_LEVEL_UPPER_LIMIT": 999,
			"NAME": "大秘境5",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/zymj002",
			"SHARE_INFO": {},
			"TOTAL_MONSTERS": 628,
			"UI_TYPE": 1,
		},
	},
	10006:
	{
		"type": "DamijingMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/killzone/levels/10006.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_10003.py",
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"MONSTER_LEVEL_UPPER_LIMIT": 999,
			"NAME": "大秘境6",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"TOTAL_MONSTERS": 628,
			"UI_TYPE": 1,
		},
	},
	10007:
	{
		"type": "DamijingMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/killzone/levels/10007.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_10001.py",
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"MONSTER_LEVEL_UPPER_LIMIT": 999,
			"NAME": "大秘境7",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"TOTAL_MONSTERS": 625,
			"UI_TYPE": 1,
		},
	},
	10008:
	{
		"type": "DamijingMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/killzone/levels/10008.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_10002.py",
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"MONSTER_LEVEL_UPPER_LIMIT": 999,
			"NAME": "大秘境8",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/zymj002",
			"SHARE_INFO": {},
			"TOTAL_MONSTERS": 628,
			"UI_TYPE": 1,
		},
	},
	10009:
	{
		"type": "DamijingMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/killzone/levels/10009.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_10003.py",
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"MONSTER_LEVEL_UPPER_LIMIT": 999,
			"NAME": "大秘境9",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"TOTAL_MONSTERS": 628,
			"UI_TYPE": 1,
		},
	},
	10010:
	{
		"type": "DamijingMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/killzone/levels/10010.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_10004.py",
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"MONSTER_LEVEL_UPPER_LIMIT": 999,
			"NAME": "大秘境10",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"TOTAL_MONSTERS": 625,
			"UI_TYPE": 1,
		},
	},
	10011:
	{
		"type": "DamijingMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/killzone/levels/10011.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_10004.py",
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"MONSTER_LEVEL_UPPER_LIMIT": 999,
			"NAME": "大秘境11",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"TOTAL_MONSTERS": 628,
			"UI_TYPE": 1,
		},
	},
	10012:
	{
		"type": "DamijingMap",
		"value":
		{
			"CAN_REBORN": True,
			"GAME_BT": "Dungeons/killzone/levels/10012.xml",
			"HINTMAXDISTANCE": 1000,
			"HINTMAXIDLEDISTANCE": 400,
			"LEVEL_PATH": "data_level_10004.py",
			"MONSTER_LEVEL_LOWER_LIMIT": 1,
			"MONSTER_LEVEL_UPPER_LIMIT": 999,
			"NAME": "大秘境12",
			"REBORN_TIME": 20.0,
			"RESOURCE_PATH": "scene/xiutz",
			"SHARE_INFO": {},
			"TOTAL_MONSTERS": 628,
			"UI_TYPE": 1,
		},
	},
}

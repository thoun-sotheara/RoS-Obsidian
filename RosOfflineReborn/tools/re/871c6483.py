# -*- coding: utf-8 -*-

name = "大逃杀通用属性表"

types = \
{
	"AirDrop":
	{
		"description": "空投规则",
		"name": "空投规则",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"ACTIVATE_TIME":
				{
					"description": "开局多久后开始空头阶段",
					"index": 1,
					"name": "开始时间(秒)",
					"type": "Integer",
				},
				"INTERVAL":
				{
					"description": "一个周期的时间",
					"index": 2,
					"name": "投放周期(秒)",
					"type": "Integer",
				},
				"RANDOM_TIMES":
				{
					"description": "随机区间",
					"index": 3,
					"name": "投放次数区间",
					"type": "Vector2",
				},
				"PLANE_SPEED":
				{
					"description": "飞机速度",
					"index": 4,
					"name": "飞机速度",
					"type": "Integer",
				},
				"HEIGHT":
				{
					"description": "飞行高度",
					"index": 5,
					"name": "飞行高度",
					"type": "Integer",
				},
				"DROP_SPEED":
				{
					"description": "下降速度",
					"index": 6,
					"name": "下降速度",
					"type": "Integer",
				},
			},
		},
	},
	"BattleGroundBombParam":
	{
		"description": "大逃杀轰炸区规则",
		"name": "大逃杀轰炸区规则",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"BOMB_REGION_RADIUS":
				{
					"description": "轰炸区半径",
					"index": 1,
					"name": "轰炸区半径",
					"type": "Integer",
				},
				"BOMB_DURATION":
				{
					"description": "每次轰炸区持续时间（秒）",
					"index": 2,
					"name": "每次轰炸区持续时间（秒）",
					"type": "Integer",
				},
				"BOMB_COUNT":
				{
					"description": "每次轰炸投放的炸弹数量",
					"index": 3,
					"name": "每次轰炸投放的炸弹数量",
					"type": "Integer",
				},
				"BOMB_RANGE":
				{
					"description": "每枚炸弹的半径",
					"index": 4,
					"name": "每枚炸弹的半径",
					"type": "Float",
				},
				"BOMB_PERSIST_TIME":
				{
					"description": "刷新轰炸区总时间（秒）",
					"index": 5,
					"name": "刷新轰炸区总时间（秒）",
					"type": "Integer",
				},
				"BOMB_FIRST_TIME_DELAY":
				{
					"description": "首次轰炸区出现延时（秒）",
					"index": 6,
					"name": "首次轰炸区出现延时（秒）",
					"type": "Integer",
				},
				"START_BOMB_DELAY":
				{
					"description": "开始轰炸出现延时（秒）",
					"index": 7,
					"name": "开始轰炸出现延时（秒）",
					"type": "Integer",
				},
				"BOMB_REGION_INTERVAL":
				{
					"description": "轰炸区刷新间隔（秒）",
					"index": 8,
					"name": "轰炸区刷新间隔（秒）",
					"type": "Integer",
				},
			},
		},
	},
	"BattleGroundCircleParam":
	{
		"description": "大逃杀缩圈规则",
		"name": "大逃杀缩圈规则",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"RADIUS":
				{
					"description": "缩圈半径",
					"index": 1,
					"name": "缩圈半径",
					"type": "Integer",
				},
				"CENTER_FACTOR":
				{
					"description": "中心点偏移参数",
					"index": 2,
					"name": "中心点偏移参数",
					"type":
					{
						"__inherit__": "Float",
						"default": 1.5,
					},
				},
				"CENTER_RADIUS":
				{
					"description": "缩圈限制半径",
					"index": 3,
					"name": "缩圈限制半径",
					"type": "Float",
				},
				"PREPARE_TIME":
				{
					"description": "准备时间",
					"index": 4,
					"name": "准备时间（秒）",
					"type": "Integer",
				},
				"SCALE_TIME":
				{
					"description": "缩圈时间",
					"index": 5,
					"name": "缩圈时间（秒）",
					"type": "Integer",
				},
				"REMIND_TIME":
				{
					"description": "提醒时间点",
					"index": 6,
					"name": "提醒时间点（秒）",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "Integer",
					},
				},
				"DAMAGE":
				{
					"description": "圈外单次伤害",
					"index": 7,
					"name": "圈外单次伤害",
					"type": "Integer",
				},
				"INTERVAL":
				{
					"description": "圈外伤害时间间隔",
					"index": 8,
					"name": "圈外伤害时间间隔",
					"type":
					{
						"__inherit__": "Float",
						"default": 1.0,
					},
				},
				"SINGLE_CIRCLE_BOUND_BOX":
				{
					"description": "每个圈的缩圈外框",
					"index": 9,
					"name": "缩圈外框",
					"type": "Vector4",
				},
			},
		},
	},
	"BattleGroundParam":
	{
		"description": "大逃杀参数",
		"name": "大逃杀参数",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"INIT_BLUE_CIRCLE_POSITION":
				{
					"description": "初始蓝圈坐标",
					"index": 1,
					"name": "初始蓝圈坐标",
					"type": "Vector2",
				},
				"INIT_BLUE_CIRCLE_RADIUS":
				{
					"description": "初始蓝圈半径",
					"index": 2,
					"name": "初始蓝圈半径",
					"type": "Integer",
				},
				"INIT_WHITE_CIRCLE_RADIUS":
				{
					"description": "初始白圈半径",
					"index": 3,
					"name": "初始白圈半径",
					"type": "Integer",
				},
				"CIRCLE_BOUND_BOX":
				{
					"description": "缩圈外框",
					"index": 3,
					"name": "缩圈外框",
					"type": "Vector4",
				},
				"FIRST_WHITE_CIRCLE_TIME":
				{
					"description": "首次白圈出现时间",
					"index": 4,
					"name": "首次白圈出现时间（秒）",
					"type": "Integer",
				},
				"INIT_DAMAGE":
				{
					"description": "初始圈外伤害",
					"index": 5,
					"name": "初始圈外伤害（/秒）",
					"type": "Integer",
				},
				"WOUNDED_DAMAGE":
				{
					"description": "击倒伤害",
					"index": 6,
					"name": "击倒伤害",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "Integer",
					},
				},
				"HEAL_TIME":
				{
					"description": "治愈队友时间",
					"index": 7,
					"name": "治愈队友时间",
					"type": "Float",
				},
				"HEAL_HP":
				{
					"description": "治愈之后血量",
					"index": 8,
					"name": "治愈之后血量",
					"type": "Integer",
				},
				"CIRCLE_PARAM":
				{
					"description": "缩圈规则",
					"index": 9,
					"name": "缩圈规则",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "BattleGroundCircleParam",
					},
				},
				"PLANE_PARAM":
				{
					"description": "飞机飞行规则",
					"index": 10,
					"name": "飞机飞行规则",
					"type": "BattleGroundPlaneParam",
				},
				"AIR_DROP":
				{
					"description": "空投规则",
					"index": 11,
					"name": "空投规则",
					"type": "AirDrop",
				},
				"BOMB_PARAM":
				{
					"description": "轰炸区规则",
					"index": 12,
					"name": "轰炸区规则",
					"type": "BattleGroundBombParam",
				},
				"SKYDIVING_PARAM":
				{
					"description": "跳伞规则",
					"index": 13,
					"name": "跳伞规则",
					"type": "BattleGroundSkyDivingParam",
				},
				"TUTORIAL_CIRCLE_PARAM":
				{
					"description": "大逃杀教学专用规则",
					"index": 15,
					"name": "大逃杀教学专用规则",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "TutorialCircleParam",
					},
				},
				"TUTORIAL_PARAM":
				{
					"description": "大逃杀教学其他规则",
					"index": 16,
					"name": "大逃杀教学其他规则",
					"type": "OtherTutorialParam",
				},
				"PULSE_BOMB":
				{
					"description": "毒气弹",
					"index": 17,
					"name": "毒气弹",
					"type": "PulseBomb",
				},
				"QUICK_MODE_PARAM":
				{
					"description": "速战速决（快速模式）专用规则",
					"index": 18,
					"name": "速战速决（快速模式）专用规则",
					"type": "QuickModeParam",
				},
				"BORN_PROP":
				{
					"description": "落地自带物品",
					"index": 19,
					"name": "落地自带物品",
					"type":
					{
						"__inherit__": "Dict",
						"keytype": "String",
						"valuetype":
						{
							"__inherit__": "List",
							"elementtype":
							{
								"__inherit__": "Composite",
								"components":
								{
									"PROP_LIST":
									{
										"description": "物品列表（prop_id, 数目）",
										"index": 1,
										"name": "物品列表（prop_id, 数目）",
										"type":
										{
											"__inherit__": "List",
											"elementtype": "Vector2",
										},
									},
									"PROBABILITY_WEIGHT":
									{
										"description": "随机时的权重",
										"index": 2,
										"name": "随机时的权重",
										"type":
										{
											"__inherit__": "Float",
											"default": 1.0,
										},
									},
								},
							},
						},
					},
				},
				"FLIGHT_PARAM":
				{
					"description": "飞行载具规则",
					"index": 11,
					"name": "飞行载具规则",
					"type": "BattleGroundFlightParam",
				},
			},
		},
	},
	"BattleGroundPlaneParam":
	{
		"description": "大逃杀飞机飞行规则",
		"name": "大逃杀飞机飞行规则",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"SPEED":
				{
					"description": "飞行速度",
					"index": 1,
					"name": "飞行速度",
					"type": "Integer",
				},
				"HEIGHT":
				{
					"description": "飞行高度",
					"index": 2,
					"name": "飞行高度",
					"type": "Integer",
				},
				"CENTER_POS":
				{
					"description": "中心坐标",
					"index": 3,
					"name": "中心坐标",
					"type": "Vector2",
				},
				"CENTER_RADIUS":
				{
					"description": "中心半径",
					"index": 4,
					"name": "中心半径",
					"type": "Integer",
				},
				"START_RADIUS":
				{
					"description": "起点半径",
					"index": 5,
					"name": "起点半径",
					"type": "Integer",
				},
				"JUMP_BOX":
				{
					"description": "跳伞区域",
					"index": 6,
					"name": "跳伞区域",
					"type": "Vector4",
				},
				"BOUND_BOX":
				{
					"description": "跳伞可达外框",
					"index": 7,
					"name": "跳伞可达外框",
					"type": "Vector4",
				},
			},
		},
	},
	"BattleGroundFlightParam":
	{
		"description": "大逃杀飞行载具规则",
		"name": "大逃杀飞行载具规则",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"BASE_HEIGHT":
				{
					"description": "基准高度",
					"index": 1,
					"name": "基准高度",
					"type": "Float",
				},
			},
		},
	},
	"BattleGroundSkyDivingParam":
	{
		"description": "大逃杀玩家跳伞规则",
		"name": "大逃玩家跳伞规则",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"INIT_LOD_LEVEL":
				{
					"description": "初始openworld Lod区间，刚开始跳伞",
					"index": 1,
					"name": "初始openworld Lod区间",
					"type": "Vector2",
				},
				"PRIM_LOD_CHANGE_HEIGHT":
				{
					"description": "第一次切换openworld LOD级别的高度",
					"index": 2,
					"name": "第一次切换openworld LOD级别的高度",
					"type": "Integer",
				},
				"PRIM_LOD_LEVEL":
				{
					"description": "第一次切换lodopenworld Lod的区间",
					"index": 3,
					"name": "第一次切换lodopenworld Lod的区间",
					"type": "Vector2",
				},
				"SECOND_LOD_CHANGE_HEIGHT":
				{
					"description": "第二次切换openworld LOD级别的高度",
					"index": 4,
					"name": "第二次切换openworld LOD级别的高度",
					"type": "Integer",
				},
				"SECOND_LOD_LEVEL":
				{
					"description": "第二次切换lodopenworld Lod的区间",
					"index": 5,
					"name": "第二次切换lodopenworld Lod的区间",
					"type": "Vector2",
				},
				"SHOW_DETAIL_HEIGHT":
				{
					"description": "显示detail细节的高度",
					"index": 6,
					"name": "显示detail细节的高度",
					"type": "Integer",
				},
				"DETAIL_LOD_LEVEL":
				{
					"description": "切detail之后lodopenworld Lod的区间",
					"index": 7,
					"name": "切detail之后lodopenworld Lod的区间",
					"type": "Vector2",
				},
				"RESTORE_SETTING_HEIGHT":
				{
					"description": "恢复场景设置的高度",
					"index": 8,
					"name": "恢复场景设置的高度",
					"type": "Integer",
				},
				"DEFAULT_LOD_LEVEL":
				{
					"description": "落地之后lodopenworld Lod的区间",
					"index": 9,
					"name": "落地之后lodopenworld Lod的区间",
					"type": "Vector2",
				},
				"HEIGHT_CAN_OPEN_PARACHUTE":
				{
					"description": "允许打开降落伞的最大高度",
					"index": 10,
					"name": "允许打开降落伞的最大高度",
					"type": "Integer",
				},
				"HEIGHT_MUST_OPEN_PARACHUTE":
				{
					"description": "强制打开降落伞的高度,低于此高度必须开伞",
					"index": 11,
					"name": "强制开伞高度",
					"type": "Integer",
				},
				"HEIGHT_DISCARD_PARACHUTE":
				{
					"description": "弃伞高度",
					"index": 12,
					"name": "弃伞高度",
					"type": "Integer",
				},
				"FALL_SPEED":
				{
					"description": "开伞之前向左右推动摇杆产生的水平方向分速度",
					"index": 13,
					"name": "玩家推动摇杆产生的水平方向分速度",
					"type": "Float",
				},
				"FALL_DOWN_SPEED":
				{
					"description": "开伞之前不推摇杆，向前，向后推摇杆分别对应的最大下落速度",
					"index": 14,
					"name": "开伞前不冲刺的下落速度",
					"type": "Vector3",
				},
				"FALL_OUTER_FORCE_SPEED":
				{
					"description": "开伞之前的外力产生的水平速度",
					"index": 15,
					"name": "开伞前的外力加成",
					"type": "Float",
				},
				"PARACHUTE_SPEED":
				{
					"description": "开伞之后向前，向后，以及左右方向推动摇杆产生的水平速度",
					"index": 16,
					"name": "开伞后摇杆产生的水平速度",
					"type": "Vector3",
				},
				"PARACHUTE_OUTER_FORCE_SPEED":
				{
					"description": "开伞之后外力产生的水平速度",
					"index": 17,
					"name": "开伞后的外力水平速度",
					"type": "Float",
				},
				"TURN_SPEED_WITH_PARACHUTE":
				{
					"description": "开伞之后的转身速度, 单位为弧度/s",
					"index": 18,
					"name": "开伞后的转身速度",
					"type": "Float",
				},
				"ANGLE_THRESHOLD":
				{
					"description": "跳伞过程中与正交方向夹角临界值，小于此临界值时，认为其摇杆方向为正交方向",
					"index": 19,
					"name": "夹角临界值",
					"type": "Float",
				},
				"TURN_SPEED_TIME":
				{
					"description": "开伞后左右转身速度从0加速到TURN_SPEED_WITH_PARACHUTE所需时间, 与动画融合时间一致",
					"index": 20,
					"name": "加速到恒定转身速度所需时间",
					"type": "Float",
				},
				"PARACHUTE_DOWN_SPEED":
				{
					"description": "开伞后不受控，向前推摇杆与后推摇杆的最大下落速度",
					"index": 21,
					"name": "开伞后各个操作的最大下落速度",
					"type": "Vector3",
				},
				"FALL_DOWN_SPEED_ANGLE_THRESHOLD":
				{
					"description": "小于此角度阈值时，角色竖直方向分量不影响真实下落速度",
					"index": 22,
					"name": "角色速度影响跳伞下落速度的阈值",
					"type": "Float",
				},
				"INIT_LANDSCAPE_VISIBLE_DISTANCE":
				{
					"description": "初始Landscape视距",
					"index": 23,
					"name": "初始Landscape视距",
					"type": "Integer",
				},
				"PRIM_LANDSCAPE_VISIBLE_DISTANCE":
				{
					"description": "第一次切换Landscape视距",
					"index": 24,
					"name": "第一次Landscape视距",
					"type": "Integer",
				},
				"SECOND_LANDSCAPE_VISIBLE_DISTANCE":
				{
					"description": "第二次切换Landscape视距",
					"index": 25,
					"name": "第二次Landscape视距",
					"type": "Integer",
				},
				"THIRD_LANDSCAPE_VISIBLE_DISTANCE":
				{
					"description": "第三次切换Landscape视距",
					"index": 26,
					"name": "第三次Landscape视距",
					"type": "Integer",
				},
				"FOURTH_LANDSCAPE_VISIBLE_DISTANCE":
				{
					"description": "第四次切换Landscape视距",
					"index": 27,
					"name": "第四次Landscape视距",
					"type": "Integer",
				},
				"DETAIL_LANDSCAPE_VISIBLE_DISTANCE":
				{
					"description": "第五次切换Landscape视距",
					"index": 28,
					"name": "第五次Landscape视距",
					"type": "Integer",
				},
			},
		},
	},
	"OtherTutorialParam":
	{
		"description": "其他大逃杀教学参数",
		"name": "其他大逃杀教学缩圈参数",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"PLANE_START_POINT":
				{
					"description": "飞机起点",
					"index": 1,
					"name": "飞机起点",
					"type": "Vector2",
				},
				"PLANE_TARGET_POINT":
				{
					"description": "飞机目标点",
					"index": 2,
					"name": "飞机目标点",
					"type": "Vector2",
				},
				"FALL_CENTER_RADIUS":
				{
					"description": "进入跳伞区域的中心点半径",
					"index": 3,
					"name": "进入跳伞区域的中心点半径",
					"type": "Integer",
				},
			},
		},
	},
	"PulseBomb":
	{
		"description": "电磁脉冲",
		"name": "电磁脉冲",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"PROBABILITY":
				{
					"description": "触发概率",
					"index": 1,
					"name": "触发概率",
					"type": "Float",
				},
				"ALARM_TIME":
				{
					"description": "预警时间",
					"index": 2,
					"name": "预警时间",
					"type": "Integer",
				},
				"RADIUS":
				{
					"description": "半径",
					"index": 3,
					"name": "半径",
					"type": "Integer",
				},
				"SPEED":
				{
					"description": "扩散速度",
					"index": 4,
					"name": "扩散速度(m/s)",
					"type": "Integer",
				},
				"MODEL":
				{
					"description": "模型",
					"index": 5,
					"name": "模型",
					"type": "String",
				},
				"SCALE":
				{
					"description": "模型缩放",
					"index": 6,
					"name": "模型缩放",
					"type": "Float",
				},
				"DROP_TIME":
				{
					"description": "下落时间",
					"index": 7,
					"name": "下落时间(s)",
					"type": "Float",
				},
				"HEIGHT":
				{
					"description": "下落高度",
					"index": 8,
					"name": "下落高度",
					"type": "Integer",
				},
			},
		},
	},
	"QuickModeParam":
	{
		"description": "大逃杀快速模式专用规则",
		"name": "大逃杀快速模式专用规则",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"INIT_GAME_AREA_POS":
				{
					"description": "初始游戏区域列表（x,z,随机时的权重）",
					"index": 1,
					"name": "初始游戏区域列表（x,z,随机时的权重）",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "Vector3",
					},
				},
				"INIT_GAME_AREA_RADIUS":
				{
					"description": "初始游戏区域半径",
					"index": 2,
					"name": "初始游戏区域半径",
					"type": "Float",
				},
				"AIR_PLANE_CENTER_RADIUS":
				{
					"description": "飞机航向内圆半径",
					"index": 3,
					"name": "飞机航向内圆半径",
					"type": "Float",
				},
			},
		},
	},
	"TutorialCircleParam":
	{
		"description": "大逃杀教学缩圈参数",
		"name": "大逃杀教学缩圈参数",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"WHITE_CIRCLE_CENTER":
				{
					"description": "安全区圆心坐标",
					"index": 1,
					"name": "安全区圆心坐标",
					"type": "Vector2",
				},
				"WHITE_CIRCLE_RADIUS":
				{
					"description": "安全区半径",
					"index": 2,
					"name": "安全区半径",
					"type": "Integer",
				},
				"BLUE_CIRCLE_CENTER":
				{
					"description": "毒圈圆心坐标",
					"index": 3,
					"name": "毒圈圆心坐标",
					"type": "Vector2",
				},
				"BLUE_CIRCLE_RADIUS":
				{
					"description": "毒圈半径",
					"index": 4,
					"name": "毒圈半径",
					"type": "Integer",
				},
				"PREPARE_TIME":
				{
					"description": "准备时间（秒）",
					"index": 5,
					"name": "准备时间（秒）",
					"type": "Integer",
				},
				"REMIND_TIME":
				{
					"description": "提醒时间点",
					"index": 6,
					"name": "提醒时间点（秒）",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "Integer",
					},
				},
			},
		},
	},
}

data = \
{
	701:
	{
		"type": "BattleGroundParam",
		"value":
		{
			"AIR_DROP":
			{
				"ACTIVATE_TIME": 15000,
				"DROP_SPEED": 75,
				"HEIGHT": 4000,
				"INTERVAL": 180,
				"PLANE_SPEED": 750,
				"RANDOM_TIMES": (3, 4),
			},
			"BOMB_PARAM":
			{
				"BOMB_COUNT": 45,
				"BOMB_DURATION": 45,
				"BOMB_FIRST_TIME_DELAY": 9000,
				"BOMB_PERSIST_TIME": 480,
				"BOMB_RANGE": 100.0,
				"BOMB_REGION_INTERVAL": 15,
				"BOMB_REGION_RADIUS": 2400,
				"START_BOMB_DELAY": 30,
			},
			"CIRCLE_BOUND_BOX": (-26666.98, -23742.09, 11627.52, 14479.44),
			"CIRCLE_PARAM":
			[
				{
					"DAMAGE": 5,
					"PREPARE_TIME": 1,
					"RADIUS": 8950,
					"SCALE_TIME": 9999,
				},
				{
					"DAMAGE": 5,
					"PREPARE_TIME": 1,
					"RADIUS": 1026,
					"SCALE_TIME": 10,
				},
			],
			"FIRST_WHITE_CIRCLE_TIME": 90,
			"HEAL_HP": 15,
			"HEAL_TIME": 10.0,
			"INIT_BLUE_CIRCLE_POSITION": (-6657, -4984),
			"INIT_BLUE_CIRCLE_RADIUS": 15600,
			"INIT_DAMAGE": 1,
			"INIT_WHITE_CIRCLE_RADIUS": 9635,
			"PLANE_PARAM":
			{
				"BOUND_BOX": (-7786, -4201.34, -5786.48, -2201.99),
				"CENTER_POS": (-6786.22, -3201.82),
				"CENTER_RADIUS": 1,
				"HEIGHT": 10000,
				"JUMP_BOX": (-7786, -4201.34, -5786.48, -2201.99),
				"SPEED": 3600,
				"START_RADIUS": 30000,
			},
			"PULSE_BOMB": {},
			"QUICK_MODE_PARAM": {},
			"SKYDIVING_PARAM":
			{
				"ANGLE_THRESHOLD": 45.0,
				"DEFAULT_LOD_LEVEL": (0, 1),
				"DETAIL_LANDSCAPE_VISIBLE_DISTANCE": 10000,
				"DETAIL_LOD_LEVEL": (2, 3),
				"FALL_DOWN_SPEED": (300, 175, 200),
				"FALL_OUTER_FORCE_SPEED": 120,
				"FALL_SPEED": 150.0,
				"FOURTH_LANDSCAPE_VISIBLE_DISTANCE": 15000,
				"HEIGHT_CAN_OPEN_PARACHUTE": 5000,
				"HEIGHT_DISCARD_PARACHUTE": 60,
				"HEIGHT_MUST_OPEN_PARACHUTE": 2000,
				"INIT_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"INIT_LOD_LEVEL": (6, 7),
				"PARACHUTE_DOWN_SPEED": (75, 120, 90),
				"PARACHUTE_OUTER_FORCE_SPEED": 75.0,
				"PARACHUTE_SPEED": (75, 75, 75),
				"PRIM_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"PRIM_LOD_CHANGE_HEIGHT": 7000,
				"PRIM_LOD_LEVEL": (4, 7),
				"RESTORE_SETTING_HEIGHT": 2000,
				"SECOND_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"SECOND_LOD_CHANGE_HEIGHT": 5000,
				"SECOND_LOD_LEVEL": (3, 6),
				"SHOW_DETAIL_HEIGHT": 4000,
				"THIRD_LANDSCAPE_VISIBLE_DISTANCE": 30000,
				"TURN_SPEED_TIME": 0.6,
				"TURN_SPEED_WITH_PARACHUTE": 1.0,
			},
			"TUTORIAL_CIRCLE_PARAM":
			[
				{
					"BLUE_CIRCLE_CENTER": (-6657, -4984),
					"BLUE_CIRCLE_RADIUS": 15600,
					"PREPARE_TIME": 1,
					"WHITE_CIRCLE_CENTER": (-2769.37, -8590.63),
					"WHITE_CIRCLE_RADIUS": 9635,
				},
				{
					"BLUE_CIRCLE_CENTER": (-5298, -4277),
					"BLUE_CIRCLE_RADIUS": 2130,
					"PREPARE_TIME": 1,
					"WHITE_CIRCLE_CENTER": (-5298, -4277),
					"WHITE_CIRCLE_RADIUS": 1026,
				},
			],
			"TUTORIAL_PARAM":
			{
				"FALL_CENTER_RADIUS": 1000,
				"PLANE_START_POINT": (-26666.98, -23742.09),
				"PLANE_TARGET_POINT": (-6786.22, -3201.82),
			},
			"WOUNDED_DAMAGE": [0, 3, 5, 10, 100],
		},
	},
	704:
	{
		"type": "BattleGroundParam",
		"value":
		{
			"AIR_DROP":
			{
				"ACTIVATE_TIME": 15000,
				"DROP_SPEED": 75,
				"HEIGHT": 4000,
				"INTERVAL": 180,
				"PLANE_SPEED": 750,
				"RANDOM_TIMES": (3, 4),
			},
			"BOMB_PARAM":
			{
				"BOMB_COUNT": 45,
				"BOMB_DURATION": 45,
				"BOMB_FIRST_TIME_DELAY": 9000,
				"BOMB_PERSIST_TIME": 480,
				"BOMB_RANGE": 100.0,
				"BOMB_REGION_INTERVAL": 15,
				"BOMB_REGION_RADIUS": 2400,
				"START_BOMB_DELAY": 30,
			},
			"CIRCLE_BOUND_BOX": (-26666.98, -23742.09, 11627.52, 14479.44),
			"CIRCLE_PARAM":
			[
				{
					"DAMAGE": 5,
					"PREPARE_TIME": 30,
					"RADIUS": 3000,
					"SCALE_TIME": 30,
					"SINGLE_CIRCLE_BOUND_BOX": (-22314.98, -22048.09, 8707.52, 11654.44),
				},
				{
					"DAMAGE": 5,
					"PREPARE_TIME": 30,
					"RADIUS": 1500,
					"SCALE_TIME": 30,
					"SINGLE_CIRCLE_BOUND_BOX": (-22314.98, -22048.09, 8707.52, 11654.44),
				},
			],
			"FIRST_WHITE_CIRCLE_TIME": 90,
			"HEAL_HP": 15,
			"HEAL_TIME": 10.0,
			"INIT_BLUE_CIRCLE_POSITION": (-6657, -4984),
			"INIT_BLUE_CIRCLE_RADIUS": 15600,
			"INIT_DAMAGE": 5,
			"INIT_WHITE_CIRCLE_RADIUS": 9635,
			"PLANE_PARAM":
			{
				"BOUND_BOX": (-7786, -4201.34, -5786.48, -2201.99),
				"CENTER_POS": (-6786.22, -3201.82),
				"CENTER_RADIUS": 1,
				"HEIGHT": 10000,
				"JUMP_BOX": (-7786, -4201.34, -5786.48, -2201.99),
				"SPEED": 3600,
				"START_RADIUS": 30000,
			},
			"PULSE_BOMB": {},
			"QUICK_MODE_PARAM":
			{
				"INIT_GAME_AREA_POS": [(-5298, -4277, 1.0)],
				"INIT_GAME_AREA_RADIUS": 10000.0,
			},
			"SKYDIVING_PARAM":
			{
				"ANGLE_THRESHOLD": 45.0,
				"DEFAULT_LOD_LEVEL": (0, 1),
				"DETAIL_LANDSCAPE_VISIBLE_DISTANCE": 10000,
				"DETAIL_LOD_LEVEL": (2, 3),
				"FALL_DOWN_SPEED": (300, 175, 200),
				"FALL_OUTER_FORCE_SPEED": 120.0,
				"FALL_SPEED": 150.0,
				"FOURTH_LANDSCAPE_VISIBLE_DISTANCE": 15000,
				"HEIGHT_CAN_OPEN_PARACHUTE": 5000,
				"HEIGHT_DISCARD_PARACHUTE": 60,
				"HEIGHT_MUST_OPEN_PARACHUTE": 2000,
				"INIT_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"INIT_LOD_LEVEL": (6, 7),
				"PARACHUTE_DOWN_SPEED": (75, 120, 90),
				"PARACHUTE_OUTER_FORCE_SPEED": 75.0,
				"PARACHUTE_SPEED": (75, 75, 75),
				"PRIM_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"PRIM_LOD_CHANGE_HEIGHT": 7000,
				"PRIM_LOD_LEVEL": (4, 7),
				"RESTORE_SETTING_HEIGHT": 2000,
				"SECOND_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"SECOND_LOD_CHANGE_HEIGHT": 5000,
				"SECOND_LOD_LEVEL": (3, 6),
				"SHOW_DETAIL_HEIGHT": 4000,
				"THIRD_LANDSCAPE_VISIBLE_DISTANCE": 30000,
				"TURN_SPEED_TIME": 0.6,
				"TURN_SPEED_WITH_PARACHUTE": 1.0,
			},
			"TUTORIAL_CIRCLE_PARAM":
			[
				{
					"BLUE_CIRCLE_CENTER": (-6657, -4984),
					"BLUE_CIRCLE_RADIUS": 15600,
					"PREPARE_TIME": 1,
					"WHITE_CIRCLE_CENTER": (-2769.37, -8590.63),
					"WHITE_CIRCLE_RADIUS": 9635,
				},
				{
					"BLUE_CIRCLE_CENTER": (-5298, -4277),
					"BLUE_CIRCLE_RADIUS": 2130,
					"PREPARE_TIME": 1,
					"WHITE_CIRCLE_CENTER": (-5298, -4277),
					"WHITE_CIRCLE_RADIUS": 1026,
				},
			],
			"TUTORIAL_PARAM":
			{
				"FALL_CENTER_RADIUS": 1000,
				"PLANE_START_POINT": (-26666.98, -23742.09),
				"PLANE_TARGET_POINT": (-6786.22, -3201.82),
			},
			"WOUNDED_DAMAGE": [0, 3, 5, 10, 100],
		},
	},
	799:
	{
		"type": "BattleGroundParam",
		"value":
		{
			"AIR_DROP":
			{
				"ACTIVATE_TIME": 120,
				"DROP_SPEED": 50,
				"HEIGHT": 4000,
				"INTERVAL": 150,
				"PLANE_SPEED": 1000,
				"RANDOM_TIMES": (6, 7),
			},
			"BOMB_PARAM":
			{
				"BOMB_COUNT": 45,
				"BOMB_DURATION": 45,
				"BOMB_FIRST_TIME_DELAY": 90,
				"BOMB_PERSIST_TIME": 360,
				"BOMB_RANGE": 100.0,
				"BOMB_REGION_INTERVAL": 15,
				"BOMB_REGION_RADIUS": 2000,
				"START_BOMB_DELAY": 30,
			},
			"CIRCLE_BOUND_BOX": (-22429.98, -20648.09, 8450.52, 10375.44),
			"CIRCLE_PARAM":
			[
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 1,
					"INTERVAL": 5.0,
					"PREPARE_TIME": 270,
					"RADIUS": 16000,
					"REMIND_TIME": [40, 100, 160, 190, 210, 290],
					"SCALE_TIME": 180,
					"SINGLE_CIRCLE_BOUND_BOX": (-22314.98, -22048.09, 8707.52, 11654.44),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 1,
					"INTERVAL": 3.3,
					"PREPARE_TIME": 150,
					"RADIUS": 10000,
					"REMIND_TIME": [30, 90, 120, 140],
					"SCALE_TIME": 150,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 1,
					"INTERVAL": 2.0,
					"PREPARE_TIME": 120,
					"RADIUS": 6000,
					"REMIND_TIME": [60, 90, 110],
					"SCALE_TIME": 120,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 1,
					"PREPARE_TIME": 120,
					"RADIUS": 3000,
					"REMIND_TIME": [20, 50, 70],
					"SCALE_TIME": 80,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 2,
					"PREPARE_TIME": 90,
					"RADIUS": 1500,
					"REMIND_TIME": [30, 50, 55],
					"SCALE_TIME": 60,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 3,
					"PREPARE_TIME": 90,
					"RADIUS": 750,
					"REMIND_TIME": [15, 35, 40],
					"SCALE_TIME": 60,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 5,
					"PREPARE_TIME": 90,
					"RADIUS": 300,
					"REMIND_TIME": [20, 25],
					"SCALE_TIME": 60,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 7,
					"PREPARE_TIME": 120,
					"SCALE_TIME": 120,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
			],
			"FIRST_WHITE_CIRCLE_TIME": 90,
			"HEAL_HP": 15,
			"HEAL_TIME": 10.0,
			"INIT_BLUE_CIRCLE_POSITION": (-7507, -4674),
			"INIT_BLUE_CIRCLE_RADIUS": 32000,
			"INIT_DAMAGE": 1,
			"INIT_WHITE_CIRCLE_RADIUS": 38000,
			"PLANE_PARAM":
			{
				"BOUND_BOX": (-27838, -25270, 13108, 15676),
				"CENTER_POS": (-7507, -4674),
				"CENTER_RADIUS": 10000,
				"HEIGHT": 10000,
				"JUMP_BOX": (-22837.48, -19919.99, 7798.02, 10657.34),
				"SPEED": 727,
				"START_RADIUS": 30000,
			},
			"PULSE_BOMB":
			{
				"ALARM_TIME": 5,
				"DROP_TIME": 8,
				"HEIGHT": 4000,
				"MODEL": "item/xiutz_chest01/xiutz_chest01.gim",
				"PROBABILITY": 0.5,
				"RADIUS": 100,
				"SCALE": 1.0,
				"SPEED": 10,
			},
			"QUICK_MODE_PARAM": {},
			"SKYDIVING_PARAM":
			{
				"ANGLE_THRESHOLD": 45.0,
				"DEFAULT_LOD_LEVEL": (0, 1),
				"DETAIL_LANDSCAPE_VISIBLE_DISTANCE": 10000,
				"DETAIL_LOD_LEVEL": (2, 2),
				"FALL_DOWN_SPEED": (450, 450, 400),
				"FALL_DOWN_SPEED_ANGLE_THRESHOLD": 30,
				"FALL_OUTER_FORCE_SPEED": 120,
				"FALL_SPEED": 150.0,
				"FOURTH_LANDSCAPE_VISIBLE_DISTANCE": 15000,
				"HEIGHT_CAN_OPEN_PARACHUTE": 5000,
				"HEIGHT_DISCARD_PARACHUTE": 75,
				"HEIGHT_MUST_OPEN_PARACHUTE": 2000,
				"INIT_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"INIT_LOD_LEVEL": (4, 4),
				"PARACHUTE_DOWN_SPEED": (60, 96, 96),
				"PARACHUTE_OUTER_FORCE_SPEED": 75.0,
				"PARACHUTE_SPEED": (75, 75, 75),
				"PRIM_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"PRIM_LOD_CHANGE_HEIGHT": 8000,
				"PRIM_LOD_LEVEL": (4, 4),
				"RESTORE_SETTING_HEIGHT": 2000,
				"SECOND_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"SECOND_LOD_CHANGE_HEIGHT": 6500,
				"SECOND_LOD_LEVEL": (3, 3),
				"SHOW_DETAIL_HEIGHT": 5000,
				"THIRD_LANDSCAPE_VISIBLE_DISTANCE": 30000,
				"TURN_SPEED_TIME": 0.6,
				"TURN_SPEED_WITH_PARACHUTE": 2.0,
			},
			"TUTORIAL_PARAM": {},
			"WOUNDED_DAMAGE": [1, 3, 5, 10, 100],
		},
	},
	705:
	{
		"type": "BattleGroundParam",
		"value":
		{
			"AIR_DROP":
			{
				"ACTIVATE_TIME": 120,
				"DROP_SPEED": 50,
				"HEIGHT": 4000,
				"INTERVAL": 150,
				"PLANE_SPEED": 1000,
				"RANDOM_TIMES": (6, 7),
			},
			"BOMB_PARAM":
			{
				"BOMB_COUNT": 45,
				"BOMB_DURATION": 45,
				"BOMB_FIRST_TIME_DELAY": 90,
				"BOMB_PERSIST_TIME": 360,
				"BOMB_RANGE": 100.0,
				"BOMB_REGION_INTERVAL": 15,
				"BOMB_REGION_RADIUS": 2000,
				"START_BOMB_DELAY": 30,
			},
			"CIRCLE_BOUND_BOX": (-22429.98, -20648.09, 8450.52, 10375.44),
			"CIRCLE_PARAM":
			[
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 1,
					"INTERVAL": 5.0,
					"PREPARE_TIME": 270,
					"RADIUS": 16000,
					"REMIND_TIME": [40, 100, 160, 190, 210, 290],
					"SCALE_TIME": 180,
					"SINGLE_CIRCLE_BOUND_BOX": (-22314.98, -22048.09, 8707.52, 11654.44),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 1,
					"INTERVAL": 3.3,
					"PREPARE_TIME": 150,
					"RADIUS": 10000,
					"REMIND_TIME": [30, 90, 120, 140],
					"SCALE_TIME": 150,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 1,
					"INTERVAL": 2.0,
					"PREPARE_TIME": 120,
					"RADIUS": 6000,
					"REMIND_TIME": [60, 90, 110],
					"SCALE_TIME": 120,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 1,
					"PREPARE_TIME": 120,
					"RADIUS": 3000,
					"REMIND_TIME": [20, 50, 70],
					"SCALE_TIME": 80,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 2,
					"PREPARE_TIME": 90,
					"RADIUS": 1500,
					"REMIND_TIME": [30, 50, 55],
					"SCALE_TIME": 60,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 3,
					"PREPARE_TIME": 90,
					"RADIUS": 750,
					"REMIND_TIME": [15, 35, 40],
					"SCALE_TIME": 60,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 5,
					"PREPARE_TIME": 90,
					"RADIUS": 300,
					"REMIND_TIME": [20, 25],
					"SCALE_TIME": 60,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 7,
					"PREPARE_TIME": 120,
					"SCALE_TIME": 120,
					"SINGLE_CIRCLE_BOUND_BOX": (-23314.98, -23036, 9707.52, 12654.85),
				},
			],
			"FIRST_WHITE_CIRCLE_TIME": 90,
			"HEAL_HP": 15,
			"HEAL_TIME": 10.0,
			"INIT_BLUE_CIRCLE_POSITION": (-7507, -4674),
			"INIT_BLUE_CIRCLE_RADIUS": 32000,
			"INIT_DAMAGE": 1,
			"INIT_WHITE_CIRCLE_RADIUS": 38000,
			"PLANE_PARAM":
			{
				"BOUND_BOX": (-27838, -25270, 13108, 15676),
				"CENTER_POS": (-7507, -4674),
				"CENTER_RADIUS": 10000,
				"HEIGHT": 10000,
				"JUMP_BOX": (-22837.48, -19919.99, 7798.02, 10657.34),
				"SPEED": 727,
				"START_RADIUS": 30000,
			},
			"PULSE_BOMB":
			{
				"ALARM_TIME": 5,
				"DROP_TIME": 8,
				"HEIGHT": 4000,
				"MODEL": "item/xiutz_chest01/xiutz_chest01.gim",
				"PROBABILITY": 0.5,
				"RADIUS": 100,
				"SCALE": 1.0,
				"SPEED": 10,
			},
			"SKYDIVING_PARAM":
			{
				"ANGLE_THRESHOLD": 45.0,
				"DEFAULT_LOD_LEVEL": (0, 1),
				"DETAIL_LOD_LEVEL": (2, 2),
				"FALL_DOWN_SPEED": (450, 450, 400),
				"FALL_DOWN_SPEED_ANGLE_THRESHOLD": 30,
				"FALL_OUTER_FORCE_SPEED": 120,
				"FALL_SPEED": 150.0,
				"HEIGHT_CAN_OPEN_PARACHUTE": 5000,
				"HEIGHT_DISCARD_PARACHUTE": 75,
				"HEIGHT_MUST_OPEN_PARACHUTE": 2000,
				"INIT_LOD_LEVEL": (4, 4),
				"PARACHUTE_DOWN_SPEED": (60, 96, 96),
				"PARACHUTE_OUTER_FORCE_SPEED": 75.0,
				"PARACHUTE_SPEED": (75, 75, 75),
				"PRIM_LOD_CHANGE_HEIGHT": 8000,
				"PRIM_LOD_LEVEL": (4, 4),
				"RESTORE_SETTING_HEIGHT": 2000,
				"SECOND_LOD_CHANGE_HEIGHT": 6500,
				"SECOND_LOD_LEVEL": (3, 3),
				"SHOW_DETAIL_HEIGHT": 5000,
				"TURN_SPEED_TIME": 0.6,
				"TURN_SPEED_WITH_PARACHUTE": 2.0,
				"INIT_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"PRIM_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"SECOND_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"THIRD_LANDSCAPE_VISIBLE_DISTANCE": 30000,
				"FOURTH_LANDSCAPE_VISIBLE_DISTANCE": 15000,
				"DETAIL_LANDSCAPE_VISIBLE_DISTANCE": 10000,
			},
			"TUTORIAL_PARAM": {},
			"WOUNDED_DAMAGE": [1, 3, 5, 10, 100],
		},
	},
	804:
	{
		"type": "BattleGroundParam",
		"value":
		{
			"AIR_DROP":
			{
				"ACTIVATE_TIME": 120,
				"DROP_SPEED": 50,
				"HEIGHT": 4000,
				"INTERVAL": 150,
				"PLANE_SPEED": 3000,
				"RANDOM_TIMES": (1, 3),
			},
			"BOMB_PARAM":
			{
				"BOMB_COUNT": 75,
				"BOMB_DURATION": 45,
				"BOMB_FIRST_TIME_DELAY": 3600,
				"BOMB_PERSIST_TIME": 360,
				"BOMB_RANGE": 100.0,
				"BOMB_REGION_INTERVAL": 15,
				"BOMB_REGION_RADIUS": 4000,
				"START_BOMB_DELAY": 30,
			},
			"BORN_PROP":
			[
				[
					"gun",
					[
						{
							"PROP_LIST": [(1015, 1), (1105, 30)],
						},
					],
				],
				[
					"package",
					[
						{
							"PROP_LIST": [(8, 1)],
						},
					],
				],
				[
					"armor",
					[
						{
							"PROP_LIST": [(1, 1), (5, 1)],
						},
					],
				],
			],
			"CIRCLE_BOUND_BOX": (-34796.48, -25089, 26706.34, 31875.8),
			"CIRCLE_PARAM":
			[
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 1,
					"INTERVAL": 2.0,
					"PREPARE_TIME": 120,
					"RADIUS": 7425,
					"REMIND_TIME": [60, 90, 110],
					"SCALE_TIME": 85,
					"SINGLE_CIRCLE_BOUND_BOX": (-38148.48, -31274, 34959.5, 36976.8),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 2,
					"INTERVAL": 3.0,
					"PREPARE_TIME": 90,
					"RADIUS": 3712,
					"REMIND_TIME": [30, 60, 80],
					"SCALE_TIME": 60,
					"SINGLE_CIRCLE_BOUND_BOX": (-38148.48, -31274, 34959.5, 36976.8),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 3,
					"PREPARE_TIME": 60,
					"RADIUS": 1670,
					"REMIND_TIME": [0, 30, 50],
					"SCALE_TIME": 40,
					"SINGLE_CIRCLE_BOUND_BOX": (-38148.48, -31274, 34959.5, 36976.8),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 7,
					"PREPARE_TIME": 30,
					"RADIUS": 750,
					"REMIND_TIME": [20],
					"SCALE_TIME": 20,
					"SINGLE_CIRCLE_BOUND_BOX": (-38148.48, -31274, 34959.5, 36976.8),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 11,
					"PREPARE_TIME": 30,
					"REMIND_TIME": [20],
					"SCALE_TIME": 20,
					"SINGLE_CIRCLE_BOUND_BOX": (-38148.48, -31274, 34959.5, 36976.8),
				},
			],
			"FIRST_WHITE_CIRCLE_TIME": 90,
			"FLIGHT_PARAM": {},
			"HEAL_HP": 15,
			"HEAL_TIME": 10.0,
			"INIT_BLUE_CIRCLE_POSITION": (-1091, 2305),
			"INIT_BLUE_CIRCLE_RADIUS": 64000,
			"INIT_DAMAGE": 1,
			"INIT_WHITE_CIRCLE_RADIUS": 64000,
			"PLANE_PARAM":
			{
				"BOUND_BOX": (-40845, -37479, 39545, 42776),
				"CENTER_RADIUS": 20000,
				"HEIGHT": 12500,
				"JUMP_BOX": (-28031, -20753, 23359, 24702),
				"SPEED": 2200,
				"START_RADIUS": 50000,
			},
			"PULSE_BOMB":
			{
				"ALARM_TIME": 5,
				"DROP_TIME": 8.0,
				"HEIGHT": 4000,
				"MODEL": "item/xiutz_chest01/xiutz_chest01.gim",
				"PROBABILITY": 0.5,
				"RADIUS": 100,
				"SCALE": 1.0,
				"SPEED": 10,
			},
			"QUICK_MODE_PARAM":
			{
				"AIR_PLANE_CENTER_RADIUS": 8000.0,
				"INIT_GAME_AREA_POS": [(2763, 7410, 1.0), (19455, 3448, 1.0), (16892, -18508, 1.0), (21877, -8698, 1.0), (-98, -390, 1.0), (-16468, -10176, 1.0), (-24000, -3333, 1), (-21622, -18853, 1), (-22909, 21814, 1), (-11165, 4739, 1), (7558, 21145, 1), (18492, 12242, 1), (-15310, -17892, 1.0), (-22171, -11580, 1.0), (13527, 27511, 1), (18677, 8510, 1), (-18441, -13495, 1)],
				"INIT_GAME_AREA_RADIUS": 13500.0,
			},
			"SKYDIVING_PARAM":
			{
				"ANGLE_THRESHOLD": 45.0,
				"DEFAULT_LOD_LEVEL": (0, 2),
				"DETAIL_LANDSCAPE_VISIBLE_DISTANCE": 10000,
				"DETAIL_LOD_LEVEL": (2, 3),
				"FALL_DOWN_SPEED": (450, 450, 400),
				"FALL_DOWN_SPEED_ANGLE_THRESHOLD": 30.0,
				"FALL_OUTER_FORCE_SPEED": 120.0,
				"FALL_SPEED": 150.0,
				"FOURTH_LANDSCAPE_VISIBLE_DISTANCE": 15000,
				"HEIGHT_CAN_OPEN_PARACHUTE": 6000,
				"HEIGHT_DISCARD_PARACHUTE": 75,
				"HEIGHT_MUST_OPEN_PARACHUTE": 2000,
				"INIT_LANDSCAPE_VISIBLE_DISTANCE": 81920,
				"INIT_LOD_LEVEL": (5, 6),
				"PARACHUTE_DOWN_SPEED": (60, 96, 96),
				"PARACHUTE_OUTER_FORCE_SPEED": 112.0,
				"PARACHUTE_SPEED": (112, 112, 112),
				"PRIM_LANDSCAPE_VISIBLE_DISTANCE": 61440,
				"PRIM_LOD_CHANGE_HEIGHT": 8000,
				"PRIM_LOD_LEVEL": (4, 5),
				"RESTORE_SETTING_HEIGHT": 2000,
				"SECOND_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"SECOND_LOD_CHANGE_HEIGHT": 6500,
				"SECOND_LOD_LEVEL": (3, 4),
				"SHOW_DETAIL_HEIGHT": 5000,
				"THIRD_LANDSCAPE_VISIBLE_DISTANCE": 30000,
				"TURN_SPEED_TIME": 0.6,
				"TURN_SPEED_WITH_PARACHUTE": 2.0,
			},
			"TUTORIAL_PARAM": {},
			"WOUNDED_DAMAGE": [1, 3, 5, 10, 100],
		},
	},
	899:
	{
		"type": "BattleGroundParam",
		"value":
		{
			"AIR_DROP":
			{
				"ACTIVATE_TIME": 180,
				"DROP_SPEED": 50,
				"HEIGHT": 4000,
				"INTERVAL": 180,
				"PLANE_SPEED": 1500,
				"RANDOM_TIMES": (5, 7),
			},
			"BOMB_PARAM":
			{
				"BOMB_COUNT": 75,
				"BOMB_DURATION": 45,
				"BOMB_FIRST_TIME_DELAY": 120,
				"BOMB_PERSIST_TIME": 360,
				"BOMB_RANGE": 100.0,
				"BOMB_REGION_INTERVAL": 15,
				"BOMB_REGION_RADIUS": 4000,
				"START_BOMB_DELAY": 30,
			},
			"CIRCLE_BOUND_BOX": (-34796.48, -25089, 26706.34, 31875.8),
			"CIRCLE_PARAM":
			[
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 1,
					"INTERVAL": 5.0,
					"PREPARE_TIME": 300,
					"RADIUS": 29640,
					"REMIND_TIME": [40, 100, 160, 190, 210, 290],
					"SCALE_TIME": 240,
					"SINGLE_CIRCLE_BOUND_BOX": (-27222.48, -23586, 24978.34, 31176.8),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 1,
					"INTERVAL": 3.3,
					"PREPARE_TIME": 150,
					"RADIUS": 18520,
					"REMIND_TIME": [30, 90, 120, 140],
					"SCALE_TIME": 150,
					"SINGLE_CIRCLE_BOUND_BOX": (-38148.48, -31274, 34959.5, 36976.8),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 1,
					"INTERVAL": 2.0,
					"PREPARE_TIME": 120,
					"RADIUS": 11110,
					"REMIND_TIME": [60, 90, 110],
					"SCALE_TIME": 120,
					"SINGLE_CIRCLE_BOUND_BOX": (-38148.48, -31274, 34959.5, 36976.8),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 1,
					"PREPARE_TIME": 120,
					"RADIUS": 5550,
					"REMIND_TIME": [20, 50, 70],
					"SCALE_TIME": 100,
					"SINGLE_CIRCLE_BOUND_BOX": (-38148.48, -31274, 34959.5, 36976.8),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 2,
					"PREPARE_TIME": 90,
					"RADIUS": 2770,
					"REMIND_TIME": [30, 50, 55],
					"SCALE_TIME": 80,
					"SINGLE_CIRCLE_BOUND_BOX": (-38148.48, -31274, 34959.5, 36976.8),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 3,
					"PREPARE_TIME": 90,
					"RADIUS": 1380,
					"REMIND_TIME": [15, 35, 40],
					"SCALE_TIME": 60,
					"SINGLE_CIRCLE_BOUND_BOX": (-38148.48, -31274, 34959.5, 36976.8),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 5,
					"PREPARE_TIME": 90,
					"RADIUS": 550,
					"REMIND_TIME": [20, 25],
					"SCALE_TIME": 60,
					"SINGLE_CIRCLE_BOUND_BOX": (-38148.48, -31274, 34959.5, 36976.8),
				},
				{
					"CENTER_FACTOR": 2.0,
					"DAMAGE": 7,
					"PREPARE_TIME": 120,
					"SCALE_TIME": 120,
					"SINGLE_CIRCLE_BOUND_BOX": (-38148.48, -31274, 34959.5, 36976.8),
				},
			],
			"FIRST_WHITE_CIRCLE_TIME": 120,
			"FLIGHT_PARAM": {},
			"HEAL_HP": 15,
			"HEAL_TIME": 10.0,
			"INIT_BLUE_CIRCLE_POSITION": (-1091, 2305),
			"INIT_BLUE_CIRCLE_RADIUS": 64000,
			"INIT_DAMAGE": 1,
			"INIT_WHITE_CIRCLE_RADIUS": 64000,
			"PLANE_PARAM":
			{
				"BOUND_BOX": (-40845, -37479, 39545, 42776),
				"CENTER_RADIUS": 20000,
				"HEIGHT": 12500,
				"JUMP_BOX": (-28031, -20753, 23359, 24702),
				"SPEED": 1090,
				"START_RADIUS": 50000,
			},
			"PULSE_BOMB":
			{
				"ALARM_TIME": 5,
				"DROP_TIME": 8,
				"HEIGHT": 4000,
				"MODEL": "item/xiutz_chest01/xiutz_chest01.gim",
				"PROBABILITY": 0.5,
				"RADIUS": 100,
				"SCALE": 1.0,
				"SPEED": 10,
			},
			"QUICK_MODE_PARAM": {},
			"SKYDIVING_PARAM":
			{
				"ANGLE_THRESHOLD": 45.0,
				"DEFAULT_LOD_LEVEL": (0, 2),
				"DETAIL_LANDSCAPE_VISIBLE_DISTANCE": 10000,
				"DETAIL_LOD_LEVEL": (2, 3),
				"FALL_DOWN_SPEED": (450, 450, 400),
				"FALL_DOWN_SPEED_ANGLE_THRESHOLD": 30,
				"FALL_OUTER_FORCE_SPEED": 120.0,
				"FALL_SPEED": 150.0,
				"FOURTH_LANDSCAPE_VISIBLE_DISTANCE": 15000,
				"HEIGHT_CAN_OPEN_PARACHUTE": 6000,
				"HEIGHT_DISCARD_PARACHUTE": 75,
				"HEIGHT_MUST_OPEN_PARACHUTE": 2000,
				"INIT_LANDSCAPE_VISIBLE_DISTANCE": 81920,
				"INIT_LOD_LEVEL": (5, 6),
				"PARACHUTE_DOWN_SPEED": (60, 96, 96),
				"PARACHUTE_OUTER_FORCE_SPEED": 112.0,
				"PARACHUTE_SPEED": (112, 112, 112),
				"PRIM_LANDSCAPE_VISIBLE_DISTANCE": 61440,
				"PRIM_LOD_CHANGE_HEIGHT": 8000,
				"PRIM_LOD_LEVEL": (4, 5),
				"RESTORE_SETTING_HEIGHT": 2000,
				"SECOND_LANDSCAPE_VISIBLE_DISTANCE": 40960,
				"SECOND_LOD_CHANGE_HEIGHT": 6500,
				"SECOND_LOD_LEVEL": (3, 4),
				"SHOW_DETAIL_HEIGHT": 5000,
				"THIRD_LANDSCAPE_VISIBLE_DISTANCE": 30000,
				"TURN_SPEED_TIME": 0.6,
				"TURN_SPEED_WITH_PARACHUTE": 2.0,
			},
			"TUTORIAL_PARAM": {},
			"WOUNDED_DAMAGE": [1, 3, 5, 10, 100],
		},
	},
}

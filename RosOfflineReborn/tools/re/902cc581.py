# -*- coding: utf-8 -*-

name = "BOT配置表"

types = \
{
	"BOTConfig":
	{
		"description": "BOT配置",
		"name": "BOT配置",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"NAME":
				{
					"description": "配置名称",
					"index": 1,
					"name": "配置名称",
					"type": "String",
				},
				"CIRCLE_PARAM":
				{
					"description": "缩圈规则",
					"index": 2,
					"name": "缩圈规则",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "BotCircleParam",
					},
				},
				"REFRESH_PARAM":
				{
					"description": "基于密度的刷新规则",
					"index": 3,
					"name": "基于密度的刷新规则",
					"type":
					{
						"__inherit__": "Composite",
						"components":
						{
							"REFRESH_TIME":
							{
								"description": "机器人强制刷新时间",
								"index": 0,
								"name": "机器人强制刷新时间",
								"type": "Float",
							},
							"REFRESH_INTERVAL":
							{
								"description": "机器人分组刷新间隔",
								"index": 0,
								"name": "机器人分组刷新间隔",
								"type": "Float",
							},
							"GRID_SIZE":
							{
								"description": "格子尺寸",
								"index": 1,
								"name": "格子尺寸",
								"type": "Integer",
							},
							"PLAYER_DIST_WEIGHT":
							{
								"description": "玩家距离影响参数列表",
								"index": 2,
								"name": "玩家距离影响参数列表",
								"type":
								{
									"__inherit__": "List",
									"elementtype": "Float",
								},
							},
							"BOT_DIST_WEIGHT":
							{
								"description": "bot距离衰减参数列表",
								"index": 3,
								"name": "bot距离衰减参数列表",
								"type":
								{
									"__inherit__": "List",
									"elementtype": "Float",
								},
							},
							"IN_SAFE_AREA":
							{
								"description": "是否强制在安全区域",
								"index": 4,
								"name": "是否强制在安全区域",
								"type":
								{
									"__inherit__": "Boolean",
									"default": False,
								},
							},
							"MAX_GRID_NUM":
							{
								"description": "最大外延格子数",
								"index": 5,
								"name": "最大外延格子数",
								"type": "Integer",
							},
							"UNIFORM_DISTRIBUTION_THRESHOLD":
							{
								"description": "均匀分布阈值",
								"index": 6,
								"name": "均匀分布阈值",
								"type": "Float",
							},
						},
					},
				},
				"EQUIP_PARAM":
				{
					"description": "装备规则",
					"index": 4,
					"name": "装备规则",
					"type":
					{
						"__inherit__": "List",
						"elementtype":
						{
							"__inherit__": "Composite",
							"components":
							{
								"ID":
								{
									"description": "装备配置ID",
									"index": 0,
									"name": "装备配置ID",
									"type": "Integer",
								},
								"WEIGHT":
								{
									"description": "权重",
									"index": 1,
									"name": "权重",
									"type": "Float",
								},
							},
						},
					},
				},
				"SECTION_RATIO_PARAM":
				{
					"description": "段位比例参数",
					"index": 5,
					"name": "段位比例参数",
					"type":
					{
						"__inherit__": "List",
						"elementtype":
						{
							"__inherit__": "Composite",
							"components":
							{
								"MODE":
								{
									"description": "队伍人数",
									"index": 0,
									"name": "队伍人数",
									"type": "Integer",
								},
								"RATIO_LIST":
								{
									"description": "bot段位比例",
									"index": 1,
									"name": "bot段位比例",
									"type":
									{
										"__inherit__": "List",
										"elementtype": "Float",
									},
								},
							},
						},
					},
				},
				"APPEARANCE_PARAM":
				{
					"description": "外装规则",
					"index": 5,
					"name": "外装规则",
					"type":
					{
						"__inherit__": "Composite",
						"components":
						{
							"CLOTH_TOP":
							{
								"description": "上装",
								"index": 0,
								"name": "上装",
								"type":
								{
									"__inherit__": "List",
									"elementtype":
									{
										"__inherit__": "Composite",
										"components":
										{
											"ID":
											{
												"description": "外装物品表ID",
												"index": 0,
												"name": "外装物品表ID",
												"type": "Integer",
											},
											"WEIGHT":
											{
												"description": "权重",
												"index": 1,
												"name": "权重",
												"type": "Float",
											},
										},
									},
								},
							},
							"CLOTH_BOTTOM":
							{
								"description": "下装",
								"index": 0,
								"name": "下装",
								"type":
								{
									"__inherit__": "List",
									"elementtype":
									{
										"__inherit__": "Composite",
										"components":
										{
											"ID":
											{
												"description": "外装物品表ID",
												"index": 0,
												"name": "外装物品表ID",
												"type": "Integer",
											},
											"WEIGHT":
											{
												"description": "权重",
												"index": 1,
												"name": "权重",
												"type": "Float",
											},
										},
									},
								},
							},
						},
					},
				},
				"SKYDIVING_PARAM":
				{
					"description": "跳伞规则",
					"index": 6,
					"name": "跳伞规则",
					"type":
					{
						"__inherit__": "Composite",
						"components":
						{
							"TIMESPAN":
							{
								"description": "跳伞时长",
								"index": 0,
								"name": "跳伞时长",
								"type": "Float",
							},
							"BIAS":
							{
								"description": "速率波动因子",
								"index": 1,
								"name": "速率波动因子",
								"type": "Float",
							},
						},
					},
				},
			},
		},
	},
	"BotCircleParam":
	{
		"description": "缩圈规则",
		"name": "缩圈规则",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"WAIT_TIME":
				{
					"description": "等待进圈时间",
					"index": 1,
					"name": "等待进圈时间",
					"type": "Vector2",
				},
				"WHITE_CIRCLE_POSE_LIST":
				{
					"description": "白圈姿势列表",
					"index": 2,
					"name": "白圈姿势列表",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "BotPoseItem",
					},
				},
				"BLUE_CIRCLE_POSE_LIST":
				{
					"description": "蓝圈姿势列表",
					"index": 3,
					"name": "蓝圈姿势列表",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "BotPoseItem",
					},
				},
				"WANDER_CIRCLE_PARAMS":
				{
					"description": "游荡状态参数",
					"index": 4,
					"name": "游荡状态参数",
					"type":
					{
						"__inherit__": "Composite",
						"components":
						{
							"RATIO":
							{
								"description": "触发概率",
								"index": 0,
								"name": "触发概率",
								"type": "Float",
							},
							"RADIUS":
							{
								"description": "区域半径",
								"index": 1,
								"name": "区域半径",
								"type": "Float",
							},
							"POSE_LIST":
							{
								"description": "姿势列表",
								"index": 2,
								"name": "姿势列表",
								"type":
								{
									"__inherit__": "List",
									"elementtype": "BotPoseItem",
								},
							},
						},
					},
				},
				"FOLLOW_POSE_LIST":
				{
					"description": "索敌姿势列表",
					"index": 5,
					"name": "索敌姿势列表",
					"type":
					{
						"__inherit__": "List",
						"elementtype": "BotPoseItem",
					},
				},
			},
		},
	},
	"BotPoseItem":
	{
		"description": "姿势速度",
		"name": "姿势速度",
		"type":
		{
			"__inherit__": "Composite",
			"components":
			{
				"POSE":
				{
					"description": "姿势",
					"index": 1,
					"name": "姿势",
					"type":
					{
						"__inherit__": "EnumInteger",
						"default": 0,
						"enumerators": ((0, "站立"), (1, "蹲"), (2, "趴")),
					},
				},
				"SPEED_FACTOR":
				{
					"description": "速度因子",
					"index": 2,
					"name": "速度因子",
					"type": "Float",
				},
				"WEIGHT":
				{
					"description": "权重因子",
					"index": 3,
					"name": "权重因子",
					"type": "Float",
				},
			},
		},
	},
}

data = \
{
	700:
	{
		"type": "BOTConfig",
		"value":
		{
			"APPEARANCE_PARAM":
			{
				"CLOTH_BOTTOM":
				[
					{
						"ID": 2101,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2102,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2103,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2104,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2105,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2106,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2107,
						"WEIGHT": 1.0,
					},
				],
				"CLOTH_TOP":
				[
					{
						"ID": 2001,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2002,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2003,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2004,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2005,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2006,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2007,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2008,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2009,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2010,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2011,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2012,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2013,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2014,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2015,
						"WEIGHT": 1.0,
					},
				],
			},
			"CIRCLE_PARAM":
			[
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-60, 60),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-60, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 7.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-30, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-20, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-10, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.5,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (40, 40),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 1.0,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.6,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (40, 40),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 1.0,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.8,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.1,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (40, 40),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 1.0,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.5,
						},
					],
				},
			],
			"EQUIP_PARAM":
			[
				{
					"ID": 1,
					"WEIGHT": 1.0,
				},
				{
					"ID": 2,
					"WEIGHT": 1.0,
				},
				{
					"ID": 3,
					"WEIGHT": 1.0,
				},
				{
					"ID": 4,
					"WEIGHT": 1.0,
				},
			],
			"NAME": "4k图BOT普通",
			"REFRESH_PARAM":
			{
				"BOT_DIST_WEIGHT": [0.3],
				"GRID_SIZE": 500,
				"IN_SAFE_AREA": True,
				"MAX_GRID_NUM": 30,
				"PLAYER_DIST_WEIGHT": [0.0, 0.2, 2.0, 2.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.1, 0.05],
				"REFRESH_INTERVAL": 15.0,
				"REFRESH_TIME": 120.0,
				"UNIFORM_DISTRIBUTION_THRESHOLD": 3.0,
			},
			"SECTION_RATIO_PARAM":
			[
				{
					"MODE": 1,
					"RATIO_LIST": [1.0, 0.8, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 2,
					"RATIO_LIST": [1.0, 0.8, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 4,
					"RATIO_LIST": [1.0, 0.8, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 5,
					"RATIO_LIST": [1.0, 0.8, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
			],
			"SKYDIVING_PARAM":
			{
				"BIAS": 3.0,
				"TIMESPAN": 60.0,
			},
		},
	},
	800:
	{
		"type": "BOTConfig",
		"value":
		{
			"APPEARANCE_PARAM":
			{
				"CLOTH_BOTTOM":
				[
					{
						"ID": 2101,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2102,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2103,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2104,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2105,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2106,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2107,
						"WEIGHT": 1.0,
					},
				],
				"CLOTH_TOP":
				[
					{
						"ID": 2001,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2002,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2003,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2004,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2005,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2006,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2007,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2008,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2009,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2010,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2011,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2012,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2013,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2014,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2015,
						"WEIGHT": 1.0,
					},
				],
			},
			"CIRCLE_PARAM":
			[
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-60, 60),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-60, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 7.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-30, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-20, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-10, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.5,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (40, 40),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 1.0,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.6,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (40, 40),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 1.0,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.8,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.1,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (40, 40),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 1.0,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.5,
						},
					],
				},
			],
			"EQUIP_PARAM":
			[
				{
					"ID": 1,
					"WEIGHT": 1.0,
				},
				{
					"ID": 2,
					"WEIGHT": 1.0,
				},
				{
					"ID": 3,
					"WEIGHT": 1.0,
				},
				{
					"ID": 4,
					"WEIGHT": 1.0,
				},
			],
			"NAME": "8k图BOT普通",
			"REFRESH_PARAM":
			{
				"BOT_DIST_WEIGHT": [0.3],
				"GRID_SIZE": 500,
				"MAX_GRID_NUM": 50,
				"PLAYER_DIST_WEIGHT": [0.0, 0.2, 2.0, 2.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.1, 0.05],
				"REFRESH_INTERVAL": 15.0,
				"REFRESH_TIME": 130.0,
				"UNIFORM_DISTRIBUTION_THRESHOLD": 3.0,
			},
			"SECTION_RATIO_PARAM":
			[
				{
					"MODE": 1,
					"RATIO_LIST": [1.0, 0.8, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 2,
					"RATIO_LIST": [1.0, 0.8, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 4,
					"RATIO_LIST": [1.0, 0.8, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 5,
					"RATIO_LIST": [1.0, 0.8, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
			],
			"SKYDIVING_PARAM":
			{
				"BIAS": 3.0,
				"TIMESPAN": 75.0,
			},
		},
	},
	804:
	{
		"type": "BOTConfig",
		"value":
		{
			"APPEARANCE_PARAM":
			{
				"CLOTH_BOTTOM":
				[
					{
						"ID": 2101,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2102,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2103,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2104,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2105,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2106,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2107,
						"WEIGHT": 1.0,
					},
				],
				"CLOTH_TOP":
				[
					{
						"ID": 2001,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2002,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2003,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2004,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2005,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2006,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2007,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2008,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2009,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2010,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2011,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2012,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2013,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2014,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2015,
						"WEIGHT": 1.0,
					},
				],
			},
			"CIRCLE_PARAM":
			[
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-60, 60),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-60, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 7.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (30, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (30, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (30, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
					],
				},
			],
			"EQUIP_PARAM":
			[
				{
					"ID": 1,
					"WEIGHT": 1.0,
				},
				{
					"ID": 2,
					"WEIGHT": 1.0,
				},
				{
					"ID": 3,
					"WEIGHT": 1.0,
				},
				{
					"ID": 4,
					"WEIGHT": 1.0,
				},
			],
			"NAME": "8k图速战速决BOT普通",
			"REFRESH_PARAM":
			{
				"BOT_DIST_WEIGHT": [0.3],
				"GRID_SIZE": 500,
				"IN_SAFE_AREA": True,
				"MAX_GRID_NUM": 14,
				"PLAYER_DIST_WEIGHT": [0.0, 0.2, 2.0, 2.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.1, 0.05],
				"REFRESH_INTERVAL": 15.0,
				"REFRESH_TIME": 90.0,
				"UNIFORM_DISTRIBUTION_THRESHOLD": 3.0,
			},
			"SECTION_RATIO_PARAM":
			[
				{
					"MODE": 1,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
			],
			"SKYDIVING_PARAM":
			{
				"BIAS": 2.0,
				"TIMESPAN": 30.0,
			},
		},
	},
	7001:
	{
		"type": "BOTConfig",
		"value":
		{
			"APPEARANCE_PARAM":
			{
				"CLOTH_BOTTOM":
				[
					{
						"ID": 2101,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2102,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2103,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2104,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2105,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2106,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2107,
						"WEIGHT": 1.0,
					},
				],
				"CLOTH_TOP":
				[
					{
						"ID": 2001,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2002,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2003,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2004,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2005,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2006,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2007,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2008,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2009,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2010,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2011,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2012,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2013,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2014,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2015,
						"WEIGHT": 1.0,
					},
				],
			},
			"CIRCLE_PARAM":
			[
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-60, 60),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-50, 50),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 7.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-40, 40),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-30, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-20, 20),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.5,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-15, 15),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 0.1,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.6,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-15, 15),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 0.1,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.8,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.1,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-10, 10),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 0.1,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.5,
						},
					],
				},
			],
			"EQUIP_PARAM":
			[
				{
					"ID": 1,
					"WEIGHT": 1.0,
				},
				{
					"ID": 2,
					"WEIGHT": 1.0,
				},
				{
					"ID": 3,
					"WEIGHT": 1.0,
				},
				{
					"ID": 4,
					"WEIGHT": 1.0,
				},
			],
			"NAME": "4k图BOT连败",
			"REFRESH_PARAM":
			{
				"BOT_DIST_WEIGHT": [0.3],
				"GRID_SIZE": 500,
				"IN_SAFE_AREA": True,
				"MAX_GRID_NUM": 30,
				"PLAYER_DIST_WEIGHT": [0.0, 0.2, 2.0, 2.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.1, 0.05],
				"REFRESH_INTERVAL": 15.0,
				"REFRESH_TIME": 120.0,
				"UNIFORM_DISTRIBUTION_THRESHOLD": 10.0,
			},
			"SECTION_RATIO_PARAM":
			[
				{
					"MODE": 1,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 2,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 4,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 5,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
			],
			"SKYDIVING_PARAM":
			{
				"BIAS": 5.0,
				"TIMESPAN": 45.0,
			},
		},
	},
	7002:
	{
		"type": "BOTConfig",
		"value":
		{
			"APPEARANCE_PARAM":
			{
				"CLOTH_BOTTOM":
				[
					{
						"ID": 2101,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2102,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2103,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2104,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2105,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2106,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2107,
						"WEIGHT": 1.0,
					},
				],
				"CLOTH_TOP":
				[
					{
						"ID": 2001,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2002,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2003,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2004,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2005,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2006,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2007,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2008,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2009,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2010,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2011,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2012,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2013,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2014,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2015,
						"WEIGHT": 1.0,
					},
				],
			},
			"CIRCLE_PARAM":
			[
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-60, 60),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-50, 50),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 7.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-40, 40),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-30, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-20, 20),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.5,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-15, 15),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 0.1,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.6,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-15, 15),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 0.2,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.8,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.1,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-10, 10),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 0.5,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.5,
						},
					],
				},
			],
			"EQUIP_PARAM":
			[
				{
					"ID": 1,
					"WEIGHT": 1.0,
				},
				{
					"ID": 2,
					"WEIGHT": 1.0,
				},
				{
					"ID": 3,
					"WEIGHT": 1.0,
				},
				{
					"ID": 4,
					"WEIGHT": 1.0,
				},
			],
			"NAME": "4k图BOT新手",
			"REFRESH_PARAM":
			{
				"BOT_DIST_WEIGHT": [0.3],
				"GRID_SIZE": 500,
				"IN_SAFE_AREA": True,
				"MAX_GRID_NUM": 30,
				"PLAYER_DIST_WEIGHT": [0.0, 0.2, 2.0, 2.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.1, 0.05],
				"REFRESH_INTERVAL": 15.0,
				"REFRESH_TIME": 120.0,
				"UNIFORM_DISTRIBUTION_THRESHOLD": 10.0,
			},
			"SECTION_RATIO_PARAM":
			[
				{
					"MODE": 1,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 2,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 4,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 5,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
			],
			"SKYDIVING_PARAM":
			{
				"BIAS": 5.0,
				"TIMESPAN": 45.0,
			},
		},
	},
	8001:
	{
		"type": "BOTConfig",
		"value":
		{
			"APPEARANCE_PARAM":
			{
				"CLOTH_BOTTOM":
				[
					{
						"ID": 2101,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2102,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2103,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2104,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2105,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2106,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2107,
						"WEIGHT": 1.0,
					},
				],
				"CLOTH_TOP":
				[
					{
						"ID": 2001,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2002,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2003,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2004,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2005,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2006,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2007,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2008,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2009,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2010,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2011,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2012,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2013,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2014,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2015,
						"WEIGHT": 1.0,
					},
				],
			},
			"CIRCLE_PARAM":
			[
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-60, 60),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-50, 50),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 7.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-40, 40),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-30, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-20, 20),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.5,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-15, 15),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 0.1,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.6,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-15, 15),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 0.2,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.8,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.1,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-10, 10),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 0.5,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.5,
						},
					],
				},
			],
			"EQUIP_PARAM":
			[
				{
					"ID": 1,
					"WEIGHT": 1.0,
				},
				{
					"ID": 2,
					"WEIGHT": 1.0,
				},
				{
					"ID": 3,
					"WEIGHT": 1.0,
				},
				{
					"ID": 4,
					"WEIGHT": 1.0,
				},
			],
			"NAME": "8k图BOT连败",
			"REFRESH_PARAM":
			{
				"BOT_DIST_WEIGHT": [0.3],
				"GRID_SIZE": 500,
				"MAX_GRID_NUM": 50,
				"PLAYER_DIST_WEIGHT": [0.0, 0.2, 2.0, 2.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.1, 0.05],
				"REFRESH_INTERVAL": 15.0,
				"REFRESH_TIME": 130.0,
				"UNIFORM_DISTRIBUTION_THRESHOLD": 10.0,
			},
			"SECTION_RATIO_PARAM":
			[
				{
					"MODE": 1,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 2,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 4,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 5,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
			],
			"SKYDIVING_PARAM":
			{
				"BIAS": 5.0,
				"TIMESPAN": 45.0,
			},
		},
	},
	8002:
	{
		"type": "BOTConfig",
		"value":
		{
			"APPEARANCE_PARAM":
			{
				"CLOTH_BOTTOM":
				[
					{
						"ID": 2101,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2102,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2103,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2104,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2105,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2106,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2107,
						"WEIGHT": 1.0,
					},
				],
				"CLOTH_TOP":
				[
					{
						"ID": 2001,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2002,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2003,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2004,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2005,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2006,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2007,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2008,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2009,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2010,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2011,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2012,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2013,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2014,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2015,
						"WEIGHT": 1.0,
					},
				],
			},
			"CIRCLE_PARAM":
			[
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-60, 60),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-50, 50),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 7.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-40, 40),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-30, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-20, 20),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.5,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-15, 15),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 0.1,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.6,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-15, 15),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 0.2,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.8,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.1,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-10, 10),
					"WANDER_CIRCLE_PARAMS":
					{
						"POSE_LIST":
						[
							{
								"SPEED_FACTOR": 1.0,
								"WEIGHT": 0.3,
							},
							{
								"POSE": 1,
								"SPEED_FACTOR": 0.7,
								"WEIGHT": 0.7,
							},
						],
						"RADIUS": 300.0,
						"RATIO": 0.5,
					},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.1,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 2,
							"SPEED_FACTOR": 0.3,
							"WEIGHT": 0.5,
						},
					],
				},
			],
			"EQUIP_PARAM":
			[
				{
					"ID": 1,
					"WEIGHT": 1.0,
				},
				{
					"ID": 2,
					"WEIGHT": 1.0,
				},
				{
					"ID": 3,
					"WEIGHT": 1.0,
				},
				{
					"ID": 4,
					"WEIGHT": 1.0,
				},
			],
			"NAME": "8k图BOT新手",
			"REFRESH_PARAM":
			{
				"BOT_DIST_WEIGHT": [0.3],
				"GRID_SIZE": 500,
				"MAX_GRID_NUM": 50,
				"PLAYER_DIST_WEIGHT": [0.0, 0.2, 2.0, 2.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.1, 0.05],
				"REFRESH_INTERVAL": 15.0,
				"REFRESH_TIME": 130.0,
				"UNIFORM_DISTRIBUTION_THRESHOLD": 10.0,
			},
			"SECTION_RATIO_PARAM":
			[
				{
					"MODE": 1,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 2,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 4,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
				{
					"MODE": 5,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
			],
			"SKYDIVING_PARAM":
			{
				"BIAS": 5.0,
				"TIMESPAN": 45.0,
			},
		},
	},
	8041:
	{
		"type": "BOTConfig",
		"value":
		{
			"APPEARANCE_PARAM":
			{
				"CLOTH_BOTTOM":
				[
					{
						"ID": 2101,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2102,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2103,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2104,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2105,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2106,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2107,
						"WEIGHT": 1.0,
					},
				],
				"CLOTH_TOP":
				[
					{
						"ID": 2001,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2002,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2003,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2004,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2005,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2006,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2007,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2008,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2009,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2010,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2011,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2012,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2013,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2014,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2015,
						"WEIGHT": 1.0,
					},
				],
			},
			"CIRCLE_PARAM":
			[
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-20, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-20, 20),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 7.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-15, 15),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-15, 15),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-10, 10),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
					],
				},
			],
			"EQUIP_PARAM":
			[
				{
					"ID": 1,
					"WEIGHT": 1.0,
				},
				{
					"ID": 2,
					"WEIGHT": 1.0,
				},
				{
					"ID": 3,
					"WEIGHT": 1.0,
				},
				{
					"ID": 4,
					"WEIGHT": 1.0,
				},
			],
			"NAME": "8k图速战速决BOT连败",
			"REFRESH_PARAM":
			{
				"BOT_DIST_WEIGHT": [0.3],
				"GRID_SIZE": 500,
				"IN_SAFE_AREA": True,
				"MAX_GRID_NUM": 14,
				"PLAYER_DIST_WEIGHT": [0.0, 0.2, 2.0, 2.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.1, 0.05],
				"REFRESH_INTERVAL": 15.0,
				"REFRESH_TIME": 90.0,
				"UNIFORM_DISTRIBUTION_THRESHOLD": 3.0,
			},
			"SECTION_RATIO_PARAM":
			[
				{
					"MODE": 1,
					"RATIO_LIST": [1.0, 0.8, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
			],
			"SKYDIVING_PARAM":
			{
				"BIAS": 5.0,
				"TIMESPAN": 12.0,
			},
		},
	},
	8042:
	{
		"type": "BOTConfig",
		"value":
		{
			"APPEARANCE_PARAM":
			{
				"CLOTH_BOTTOM":
				[
					{
						"ID": 2101,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2102,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2103,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2104,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2105,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2106,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2107,
						"WEIGHT": 1.0,
					},
				],
				"CLOTH_TOP":
				[
					{
						"ID": 2001,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2002,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2003,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2004,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2005,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2006,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2007,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2008,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2009,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2010,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2011,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2012,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2013,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2014,
						"WEIGHT": 1.0,
					},
					{
						"ID": 2015,
						"WEIGHT": 1.0,
					},
				],
			},
			"CIRCLE_PARAM":
			[
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-20, 30),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-20, 20),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 7.0,
							"WEIGHT": 0.7,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.3,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-15, 15),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.5,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.2,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-15, 15),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
					],
				},
				{
					"BLUE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.7,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"FOLLOW_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.4,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.2,
						},
					],
					"WAIT_TIME": (-10, 10),
					"WANDER_CIRCLE_PARAMS": {},
					"WHITE_CIRCLE_POSE_LIST":
					[
						{
							"SPEED_FACTOR": 1.3,
							"WEIGHT": 0.2,
						},
						{
							"POSE": 1,
							"SPEED_FACTOR": 0.95,
							"WEIGHT": 0.3,
						},
						{
							"SPEED_FACTOR": 1.0,
							"WEIGHT": 0.5,
						},
					],
				},
			],
			"EQUIP_PARAM":
			[
				{
					"ID": 1,
					"WEIGHT": 1.0,
				},
				{
					"ID": 2,
					"WEIGHT": 1.0,
				},
				{
					"ID": 3,
					"WEIGHT": 1.0,
				},
				{
					"ID": 4,
					"WEIGHT": 1.0,
				},
			],
			"NAME": "8k图速战速决BOT新手",
			"REFRESH_PARAM":
			{
				"BOT_DIST_WEIGHT": [0.3],
				"GRID_SIZE": 500,
				"IN_SAFE_AREA": True,
				"MAX_GRID_NUM": 14,
				"PLAYER_DIST_WEIGHT": [0.0, 0.2, 2.0, 2.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.1, 0.05],
				"REFRESH_INTERVAL": 15.0,
				"REFRESH_TIME": 90.0,
				"UNIFORM_DISTRIBUTION_THRESHOLD": 3.0,
			},
			"SECTION_RATIO_PARAM":
			[
				{
					"MODE": 1,
					"RATIO_LIST": [2.0, 1.0, 0.5, 0.34, 0.0, 0.0, 0.0],
				},
			],
			"SKYDIVING_PARAM":
			{
				"BIAS": 5.0,
				"TIMESPAN": 12.0,
			},
		},
	},
}

_json_data = {
  "tableName": "pl_project",
  "base": "/project",
  "columns": {
    "id": {
      "valueType": "string",
      "front": {
        "title": "编号",
        "type": "string",
        "editable": False
      }
    },
    "createdAt": {
      "valueType": "datetime",
      "front": {
        "title": "创建时间",
        "type": "date",
        "editable": False,
        "datetime": True,
        "showInForm": False
      }
    },
    "createdBy": {
      "valueType": "string",
      "front": {
        "title": "创建人",
        "type": "string",
        "editable": False,
        "showInForm": False,
        "showInList": False
      }
    },
    "updatedAt": {
      "valueType": "datetime",
      "front": {
        "title": "更新时间",
        "type": "date",
        "editable": False,
        "datetime": True,
        "showInForm": False
      }
    },
    "updatedBy": {
      "valueType": "string",
      "front": {
        "title": "更新人",
        "type": "string",
        "editable": False,
        "showInForm": False,
        "showInList": False
      }
    },

    "name": {
      "valueType": "string",
      "front": {
        "title": "项目名称",
        "type": "string"
      }
    },
    "description": {
      "valueType": "string",
      "front": {
        "title": "项目描述",
        "type": "string"
      }
    },
    "budget": {
      "valueType": "number",
      "front": {
        "title": "项目预算金额",
        "type": "number"
      }
    },
    "leader_id": {
      "valueType": "string",
      "front": {
        "title": "项目负责人id",
        "type": "string"
      }
    },
    "leaderName": {
      "valueType": "string",
      "query": "t2.full_name",
      "front": {
        "title": "项目负责人名称",
        "type": "string"
      }
    },
    "spent": {
      "valueType": "number",
      "query": "coalesce(t4.spent, 0)",
      "front": {
        "title": "已花费金额",
        "type": "number"
      }
    },
    "balance": {
      "valueType": "number",
      "query": "(t1.budget - coalesce(t4.spent, 0))",
      "front": {
        "title": "剩余金额",
        "type": "number"
      }
    }
  },
  "joinConfig": [
    {
      "type": "left join",
      "table": "pl_user",
      "alia": "t2",
      "on": "t1.leader_id = t2.id"
    },
    {
      "type": "left join",
      "table": "(select inr_t1.proj_id as proj_id, sum(inr_t1.amount) as spent from pl_approve as inr_t1 where inr_t1.status = 'approved' group by inr_t1.proj_id)",
      "alia": "t4",
      "on": "t4.proj_id = t1.id"
    }
  ]
}

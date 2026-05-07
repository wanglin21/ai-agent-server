select id from pl_user where username = 'zhangsan';

# 第一步查主表：项目表
SELECT pl_project.id,
       pl_project.created_at,
       pl_project.updated_at,
       pl_project.created_by,
       pl_project.updated_by,
       pl_project.name,
       pl_project.description,
       pl_project.budget,
       pl_project.leader_id
FROM pl_project
where leader_id in (select id from pl_user where username = 'zhangsan');

# 独立查询项目的负责人
SELECT pl_user.id            AS pl_user_id,
       pl_user.created_at    AS pl_user_created_at,
       pl_user.updated_at    AS pl_user_updated_at,
       pl_user.created_by    AS pl_user_created_by,
       pl_user.updated_by    AS pl_user_updated_by,
       pl_user.username      AS pl_user_username,
       pl_user.full_name     AS pl_user_full_name,
       pl_user.email         AS pl_user_email,
       pl_user.valid         AS pl_user_valid,
       pl_user.hash_password AS pl_user_hash_password
FROM pl_user
WHERE pl_user.id IN ('5ab312a0-7fd0-11f0-bb5a-0242ac120002', '7a507e71-7f3f-11f0-bb5a-0242ac120002', 'c42c051f-7f27-11f0-bb5a-0242ac120002', 'u013-7fc3-11f0-bb5a-0242ac120013');

# 查询项目下的审批单
SELECT pl_approve.proj_id       AS pl_approve_proj_id,
       pl_approve.id            AS pl_approve_id,
       pl_approve.created_at    AS pl_approve_created_at,
       pl_approve.updated_at    AS pl_approve_updated_at,
       pl_approve.created_by    AS pl_approve_created_by,
       pl_approve.updated_by    AS pl_approve_updated_by,
       pl_approve.title         AS pl_approve_title,
       pl_approve.description   AS pl_approve_description,
       pl_approve.status        AS pl_approve_status,
       pl_approve.amount        AS pl_approve_amount,
       pl_approve.user_id       AS pl_approve_user_id,
       pl_approve.logs          AS pl_approve_logs,
       pl_approve.approve_from  AS pl_approve_approve_from,
       pl_approve.llm_flag      AS pl_approve_llm_flag,
       pl_approve.llm_reason    AS pl_approve_llm_reason,
       pl_approve.apply_user_id AS pl_approve_apply_user_id
FROM pl_approve
WHERE pl_approve.proj_id IN (
                             'f8fc29bd-8e46-11f0-a4ee-0242ac120002',
                             'proj006',
                             'proj007',
                             'proj008',
                             'proj009',
                             'proj010',
                             'proj011',
                             'proj012',
                             'proj013',
                             'proj014',
                             'proj015'
  )



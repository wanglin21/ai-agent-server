SELECT pl_project.id,
       pl_project.created_at,
       pl_project.updated_at,
       pl_project.created_by,
       pl_project.updated_by,
       pl_project.name,
       pl_project.description,
       pl_project.budget,
       pl_project.leader_id,
       pl_user.full_name                                 AS leader_name,
       approve_sub_query_alias.spent,
       pl_project.budget - approve_sub_query_alias.spent AS anon_1
FROM pl_project
         LEFT OUTER JOIN pl_user ON pl_project.leader_id = pl_user.id
         LEFT OUTER JOIN (
            SELECT pl_approve.proj_id AS proj_id, coalesce(sum(pl_approve.amount), 0) AS spent
            FROM pl_approve
            WHERE pl_approve.status = 'approved'
            GROUP BY pl_approve.proj_id
                          ) AS approve_sub_query_alias ON approve_sub_query_alias.proj_id = pl_project.id
WHERE pl_project.budget - approve_sub_query_alias.spent > 500000
ORDER BY pl_project.budget - approve_sub_query_alias.spent DESC

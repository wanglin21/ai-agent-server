# 查 【AI大模型】 这个项目的已花费金额
# proj_id = 'f8fc29bd-8e46-11f0-a4ee-0242ac120002'

select sum(amount)
from pl_approve sub_1
where sub_1.proj_id = 'f8fc29bd-8e46-11f0-a4ee-0242ac120002'
  and sub_1.status = 'approved';

select sub_1.proj_id as proj_id, sum(amount) as spent
from pl_approve sub_1
where sub_1.status = 'approved'
group by sub_1.proj_id;

select t1.name, t2.spent
from pl_project t1
       left join (select sub_1.proj_id as proj_id, sum(amount) as spent
                  from pl_approve sub_1
                  where sub_1.status = 'approved'
                  group by sub_1.proj_id) t2 on t1.id = t2.proj_id
order by t2.spent desc;

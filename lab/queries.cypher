// 01  分标签统计导入结果
MATCH (n) RETURN label(n) AS kind, count(n) AS total
UNION ALL
MATCH ()-[r:produce]->() RETURN 'produce' AS kind, count(r) AS total;

// 02  新建测试人物及制片边
MATCH (m:movie {id:1})
CREATE (p:person {id:900001, name:'Lab Producer', born:2001})-[:produce]->(m)
RETURN p.id AS id, p.name AS name, p.born AS born, m.title AS film;

// 03  查回测试记录
MATCH (p:person {id:900001})-[r:produce]->(m:movie)
RETURN p.name AS name, p.born AS born, type(r) AS relation, m.title AS film;

// 04  保存原年份并更新属性
MATCH (p:person {id:900001})
WITH p, p.born AS before_year
SET p.born = 2002
RETURN p.id AS id, p.name AS name, before_year, p.born AS after_year;

// 05  记录保留测试边时的聚合结果
MATCH (a:person)-[:produce]->(m:movie)<-[:produce]-(b:person)
WHERE a.id < b.id
WITH a.id AS aid, b.id AS bid, count(DISTINCT m.id) AS films
RETURN count(*) AS pairs, sum(films) AS collaborations,
       sum(CASE WHEN films >= 2 THEN 1 ELSE 0 END) AS repeated;

// 06  仅移除测试边与测试人物
MATCH (p:person {id:900001})-[r:produce]->(m:movie {id:1})
DELETE r, p;

// 07  检查测试编号和图规模
MATCH (n) RETURN 'test' AS kind, sum(CASE WHEN n.id = 900001 THEN 1 ELSE 0 END) AS total
UNION ALL MATCH (n) RETURN 'vertices' AS kind, count(n) AS total
UNION ALL MATCH ()-[r:produce]->() RETURN 'edges' AS kind, count(r) AS total;

// 08  按相同条件复算删除后的聚合结果
MATCH (a:person)-[:produce]->(m:movie)<-[:produce]-(b:person)
WHERE a.id < b.id
WITH a.id AS aid, b.id AS bid, count(DISTINCT m.id) AS films
RETURN count(*) AS pairs, sum(films) AS collaborations,
       sum(CASE WHEN films >= 2 THEN 1 ELSE 0 END) AS repeated;

// 09  查询电影 641 及三位制片人
MATCH (p:person)-[r:produce]->(m:movie {id:641})
RETURN p, r, m;

// 10  筛选至少合作两部影片的组合
MATCH (a:person)-[:produce]->(m:movie)<-[:produce]-(b:person)
WHERE a.id < b.id
WITH a.id AS aid, b.id AS bid, a.name AS producer_a, b.name AS producer_b,
     count(DISTINCT m.id) AS films
WHERE films >= 2
RETURN producer_a, producer_b, films
ORDER BY films DESC, producer_a, producer_b;

// 11  回查排名第一的组合所参与的影片
MATCH (a:person {id:665})-[:produce]->(m:movie)<-[:produce]-(b:person {id:666})
RETURN m.id AS film_id, m.title AS title ORDER BY film_id;

// 12  统计各合作频数对应的组合数
MATCH (a:person)-[:produce]->(m:movie)<-[:produce]-(b:person)
WHERE a.id < b.id
WITH a.id AS aid, b.id AS bid, count(DISTINCT m.id) AS films
RETURN films, count(*) AS pairs
ORDER BY films;

// 13  按影片统计制片人数分布
MATCH (p:person)-[:produce]->(m:movie)
WITH m.id AS movie_id, count(DISTINCT p.id) AS crew
RETURN crew, count(*) AS films ORDER BY crew;

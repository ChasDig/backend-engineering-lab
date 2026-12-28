## Вход в psql контейнера:
```bash
docker exec -it 9d1c52d0e240 bash

psql -U myuser -d mydb
```

## Очистка БД:
```sql
drop schema public cascade;
create schema if not exists public;
```

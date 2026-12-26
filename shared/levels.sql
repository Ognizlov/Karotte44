-- Gemeinsames Level-System für Who Liked, Falsche Frage, Duell und Mäxchen (nur Ergänzungen, mehrfach ausführbar)
-- XP bis Level L (n = L-1): 25,5·n + 4,5·n²  → Level 10: 594 · Level 50: 12.054 · Level 100: 46.629
begin;
alter table wl_accounts add column if not exists xp integer not null default 0;

create table if not exists wl_level_rewards (level integer not null, item text not null, primary key (level, item));
create table if not exists wl_game_awards (
  account_id uuid not null references wl_accounts(id) on delete cascade, key text not null,
  xp integer not null, coins integer not null, created_at timestamptz not null default now(), primary key (account_id, key));
create table if not exists wl_game_stats (
  account_id uuid not null references wl_accounts(id) on delete cascade, game text not null,
  games integer not null default 0, rounds integer not null default 0, hits integer not null default 0, wins integer not null default 0,
  primary key (account_id, game));
create table if not exists wl_secrets (name text primary key, hash text not null);
alter table wl_level_rewards enable row level security;
alter table wl_game_awards enable row level security;
alter table wl_game_stats enable row level security;
alter table wl_secrets enable row level security;
revoke all on wl_level_rewards, wl_game_awards, wl_game_stats, wl_secrets from public, anon, authenticated;

insert into wl_level_rewards (level, item) values
  (10,'avatar:lv-chick'), (20,'frame:lv-boost'), (30,'bg:lv-city'), (40,'avatar:lv-disco'),
  (50,'frame:lv-dragon'), (50,'avatar:lv-dragon'), (60,'bg:lv-crystal'), (70,'avatar:lv-thunder'),
  (80,'frame:lv-hole'), (90,'bg:lv-storm'), (100,'frame:lv-cosmos'), (100,'avatar:lv-cosmos'), (100,'bg:lv-cosmos')
on conflict do nothing;

create or replace function wl_level(p_xp integer) returns integer language plpgsql immutable set search_path to 'public' as $$
declare n integer := floor((-25.5 + sqrt(650.25 + 18.0 * greatest(p_xp, 0))) / 9);
begin
  while 51 * (n + 1) + 9 * (n + 1) * (n + 1) <= 2 * p_xp loop n := n + 1; end loop;
  while n > 0 and 51 * n + 9 * n * n > 2 * p_xp loop n := n - 1; end loop;
  return n + 1;
end $$;

-- XP + Münzen gutschreiben, Level-Belohnungen freischalten (nur intern aufrufbar)
create or replace function wl_add_xp(p_acc uuid, p_xp integer, p_coins integer) returns json
language plpgsql security definer set search_path to 'public' as $$
declare a wl_accounts; l0 integer; l1 integer; bonus integer := 0; items text[];
begin
  select * into a from wl_accounts where id = p_acc for update;
  if a.id is null then return null; end if;
  l0 := wl_level(a.xp); l1 := wl_level(a.xp + p_xp);
  -- je Level 10 Münzen, alle 50 Level 250, alle 100 Level 1000
  for i in l0 + 1 .. l1 loop bonus := bonus + case when i % 100 = 0 then 1000 when i % 50 = 0 then 250 else 10 end; end loop;
  select coalesce(array_agg(r.item order by r.level, r.item), '{}') into items from wl_level_rewards r
   where r.level <= l1 and not (r.item = any(a.owned));
  update wl_accounts set xp = xp + p_xp, coins = coins + p_coins + bonus, owned = owned || items where id = p_acc returning * into a;
  return json_build_object('gain_xp', p_xp, 'gain_coins', p_coins, 'bonus', bonus, 'xp', a.xp, 'level', l1, 'from', l0,
                           'coins', a.coins, 'items', items);
end $$;
revoke execute on function wl_add_xp(uuid, integer, integer) from public, anon, authenticated;

create or replace function wl_check_secret(p_secret text) returns void
language plpgsql security definer set search_path to 'public', 'extensions' as $$
begin
  if not exists (select 1 from wl_secrets where name = 'games' and hash = encode(digest(coalesce(p_secret, ''), 'sha256'), 'hex')) then
    raise exception 'Nicht erlaubt.' using errcode = '42501';
  end if;
end $$;
revoke execute on function wl_check_secret(text) from public, anon, authenticated;

-- Nur für die Spiel-Server (Falsche Frage, Duell, Mäxchen): Sitzung prüfen
create or replace function wl_game_login(p_secret text, p_token uuid) returns json
language plpgsql security definer set search_path to 'public' as $$
declare a wl_accounts;
begin
  perform wl_check_secret(p_secret);
  select * into a from wl_accounts where id = wl_session_account(p_token);
  return json_build_object('id', a.id, 'username', a.username, 'avatar', a.avatar, 'level', wl_level(a.xp));
end $$;

-- Nur für die Spiel-Server: Belohnungen gutschreiben. p_rows = [{acc,xp,coins,rounds,hits,games,wins}], je Schlüssel nur einmal
create or replace function wl_game_award(p_secret text, p_game text, p_key text, p_rows json) returns json
language plpgsql security definer set search_path to 'public' as $$
declare r record; res json; o jsonb := '{}';
begin
  perform wl_check_secret(p_secret);
  if p_game not in ('ff', 'duell', 'maexchen') or length(p_key) > 80 then raise exception 'Ungültige Spieldaten.'; end if;
  for r in select * from json_to_recordset(p_rows) as x(acc uuid, xp integer, coins integer, rounds integer, hits integer, games integer, wins integer) order by acc loop
    if r.xp is null or r.xp < 0 or r.xp > 300 or coalesce(r.coins, 0) < 0 or coalesce(r.coins, 0) > 100 then continue; end if;
    if not exists (select 1 from wl_accounts where id = r.acc) then continue; end if;
    insert into wl_game_awards (account_id, key, xp, coins) values (r.acc, p_game || ':' || p_key, r.xp, coalesce(r.coins, 0)) on conflict do nothing;
    if not found then continue; end if;
    res := wl_add_xp(r.acc, r.xp, coalesce(r.coins, 0));
    insert into wl_game_stats as s (account_id, game, games, rounds, hits, wins)
      values (r.acc, p_game, coalesce(r.games, 0), coalesce(r.rounds, 0), coalesce(r.hits, 0), coalesce(r.wins, 0))
      on conflict (account_id, game) do update set games = s.games + excluded.games, rounds = s.rounds + excluded.rounds,
        hits = s.hits + excluded.hits, wins = s.wins + excluded.wins;
    o := o || jsonb_build_object(r.acc::text, res);
  end loop;
  return o;
end $$;

-- Bestehende Funktionen: zusätzliche Felder, sonst unverändert
create or replace function wl_shop_state(p_token uuid) returns json
language plpgsql security definer set search_path to 'public' as $$
declare a wl_accounts;
begin
  select * into a from wl_accounts where id = wl_session_account(p_token);
  return json_build_object('coins', a.coins, 'owned', a.owned, 'avatar', a.avatar, 'xp', a.xp, 'level', wl_level(a.xp));
end $$;

create or replace function wl_get_stats(p_token uuid) returns json
language plpgsql security definer set search_path to 'public' as $$
declare a wl_accounts;
begin
  select acc.* into a from wl_sessions s join wl_accounts acc on acc.id = s.account_id where s.token = p_token;
  if a.id is null then raise exception 'Sitzung abgelaufen – bitte neu anmelden.' using errcode = 'P0401'; end if;
  return json_build_object('username', a.username, 'avatar', a.avatar, 'games', a.games, 'rounds', a.rounds, 'correct', a.correct,
    'best_score', a.best_score, 'play_ms', a.play_ms, 'xp', a.xp, 'level', wl_level(a.xp), 'coins', a.coins, 'owned', a.owned,
    'other', (select coalesce(json_object_agg(g.game, json_build_object('games', g.games, 'rounds', g.rounds, 'hits', g.hits, 'wins', g.wins)), '{}'::json)
                from wl_game_stats g where g.account_id = a.id));
end $$;

create or replace function wl_award_coins(p_token uuid, p_lobby_code text, p_game_no integer, p_rounds integer, p_correct integer, p_place integer)
returns json language plpgsql security definer set search_path to 'public' as $$
declare v_acc uuid := wl_session_account(p_token); l lobbies; n integer; pb integer; c integer; prev integer; a wl_accounts; x integer; r json;
begin
  select * into l from lobbies where code = p_lobby_code;
  if l.code is null or l.status <> 'finished' or coalesce(l.game_no, 0) <> p_game_no then return json_build_object('awarded', 0, 'fresh', false); end if;
  if p_rounds < 0 or p_correct < 0 or p_correct > p_rounds or p_rounds > l.total_rounds then raise exception 'Ungültige Spieldaten.'; end if;
  select count(*) into n from players where lobby_code = p_lobby_code;
  if p_place < 1 or p_place > greatest(n, 1) then raise exception 'Ungültige Spieldaten.'; end if;
  -- 4 pro Treffer + Platzbonus (anteilig bei kurzen Spielen) + 5 fürs Durchspielen ab 5 Runden, max. 100
  pb := case when n < 2 then 0 when p_place = 1 then 20 when p_place = 2 then 12 when p_place = 3 then 6 else 0 end;
  c := least(100, 4 * p_correct + round(pb * least(1.0, l.total_rounds / 10.0))::integer + case when l.total_rounds >= 5 then 5 else 0 end);
  -- XP: 10 pro geratenem Video, 10 extra pro Treffer, doppelter Platzbonus, 20 fürs Durchspielen, max. 1200
  x := least(1200, 10 * p_rounds + 10 * p_correct + round(2 * pb * least(1.0, l.total_rounds / 10.0))::integer
       + case when l.total_rounds >= 5 and p_rounds > 0 then 20 else 0 end);
  insert into wl_coin_games (account_id, lobby_code, game_no, coins) values (v_acc, p_lobby_code, p_game_no, c) on conflict do nothing;
  if not found then
    select coins into prev from wl_coin_games where account_id = v_acc and lobby_code = p_lobby_code and game_no = p_game_no;
    select * into a from wl_accounts where id = v_acc;
    return json_build_object('awarded', prev, 'fresh', false, 'coins', a.coins);
  end if;
  r := wl_add_xp(v_acc, x, c);
  return json_build_object('awarded', c, 'fresh', true, 'coins', (r->>'coins')::integer, 'lv', r);
end $$;
-- Easter Egg: Code 1111 schenkt das geheime Profilbild (steht nicht in wl_shop_items, ist also nicht zu kaufen)
create or replace function wl_egg(p_token uuid, p_code text)
returns json language plpgsql security definer set search_path to 'public' as $$
declare v_acc uuid := wl_session_account(p_token); it text := case p_code when '1111' then 'avatar:g-neon' end; neu boolean; o text[];
begin
  if it is null then raise exception 'Hier ist nichts versteckt.'; end if;
  update wl_accounts set owned = array_append(owned, it) where id = v_acc and not (it = any(owned));
  neu := found;
  select owned into o from wl_accounts where id = v_acc;
  return json_build_object('item', it, 'fresh', neu, 'owned', o);
end $$;
commit;

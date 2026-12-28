-- Wie viele Matches wurden je Spiel schon gespielt? Zählt alle, auch Gäste. Mehrfach ausführbar.
-- Ein Match zählt einmal, sobald seine erste Runde aufgelöst ist. Eine Lobby, in der nie etwas passiert, zählt nicht.
create table if not exists wl_matches (spiel text not null, key text not null, created_at timestamptz not null default now(), primary key (spiel, key));
alter table wl_matches enable row level security;
revoke all on wl_matches from anon, authenticated;

-- Startseiten: { wl: 85, ff: 1, … }
create or replace function wl_matches_zahl() returns json
language sql stable security definer set search_path to 'public' as $$
  select json_build_object('wl', 0, 'ff', 0, 'duell', 0, 'maexchen', 0)::jsonb || coalesce((select jsonb_object_agg(spiel, n) from (select spiel, count(*) n from wl_matches group by spiel) x), '{}')
$$;
grant execute on function wl_matches_zahl() to anon, authenticated;

-- Who Liked: die Datenbank zählt selbst mit
create or replace function wl_match_wl() returns trigger
language plpgsql security definer set search_path to 'public' as $$
begin
  if coalesce(new.game_no, 0) > 0 and (new.status = 'finished' or (new.status = 'playing' and (new.current_round > 1 or new.round_phase <> 'guessing'))) then
    insert into wl_matches (spiel, key) values ('wl', new.code || '-' || extract(epoch from new.created_at)::bigint || '-' || new.game_no) on conflict do nothing;
  end if;
  return null;
exception when others then return null;   -- Zählen darf nie ein Spiel stören
end $$;
drop trigger if exists wl_match_wl on lobbies;
create trigger wl_match_wl after update of status, current_round, round_phase on lobbies for each row execute function wl_match_wl();
revoke execute on function wl_match_wl() from public, anon, authenticated;

-- Falsche Frage und Duell: nur deren Server
create or replace function wl_match(p_secret text, p_game text, p_key text) returns json
language plpgsql security definer set search_path to 'public' as $$
begin
  perform wl_check_secret(p_secret);
  if p_game not in ('ff', 'duell') or length(p_key) > 80 then raise exception 'Ungültige Spieldaten.'; end if;
  insert into wl_matches (spiel, key) values (p_game, p_key) on conflict do nothing;
  return json_build_object('ok', true);
end $$;

-- Spiele mit nur einem Handy (Mäxchen, Falsche Frage lokal) melden sich selbst. Gegen Unfug höchstens 20 je Minute und 500 am Tag
create or replace function wl_match_handy(p_game text, p_id uuid) returns json
language plpgsql security definer set search_path to 'public' as $$
begin
  if p_game not in ('ff', 'maexchen') or p_id is null then raise exception 'Ungültige Spieldaten.'; end if;
  if (select count(*) from wl_matches where spiel = p_game and key like 'handy-%' and created_at > now() - interval '1 minute') < 20
    and (select count(*) from wl_matches where spiel = p_game and key like 'handy-%' and created_at > now() - interval '1 day') < 500 then
    insert into wl_matches (spiel, key) values (p_game, 'handy-' || p_id) on conflict do nothing;
  end if;
  return json_build_object('ok', true);
end $$;
grant execute on function wl_match(text, text, text), wl_match_handy(text, uuid) to anon, authenticated;

-- Einmalig: was vor dem Zähler schon gespielt wurde, soweit es noch nachweisbar ist
insert into wl_matches (spiel, key, created_at)   -- Who Liked: Lobbys, die es noch gibt
  select 'wl', l.code || '-' || extract(epoch from l.created_at)::bigint || '-' || g, l.created_at from lobbies l, generate_series(1, l.game_no) g
  where g < l.game_no or l.status <> 'playing' or l.current_round > 1 or l.round_phase <> 'guessing' on conflict do nothing;
insert into wl_matches (spiel, key, created_at)   -- Who Liked: gelöschte Lobbys, aus den Statistiken der Accounts
  select 'wl', 'alt-' || lobby_code || '-' || game_no, min(created_at) from (select lobby_code, game_no, created_at from wl_account_games union all select lobby_code, game_no, created_at from wl_coin_games) a
  where not exists (select 1 from lobbies l where l.code = a.lobby_code and l.created_at <= a.created_at) and created_at < '2026-12-29' group by lobby_code, game_no on conflict do nothing;
insert into wl_matches (spiel, key, created_at)   -- Falsche Frage und Duell: Matches mit mindestens einem Account
  select split_part(key, ':', 1), 'alt-' || split_part(key, ':', 2), min(created_at) from wl_game_awards where created_at < '2026-12-29' and split_part(key, ':', 1) in ('ff', 'duell') group by 1, 2 on conflict do nothing;

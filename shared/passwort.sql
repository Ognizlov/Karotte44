-- Neues Passwort festlegen: nur mit gültiger Anmeldung (Token), das alte Passwort wird nicht gebraucht.
-- Alle anderen Anmeldungen dieses Accounts werden beendet.
create or replace function public.wl_set_password(p_token uuid, p_password text) returns void
language plpgsql security definer set search_path to 'public', 'extensions' as $$
declare v_acc uuid := wl_session_account(p_token);
begin
  if length(coalesce(p_password, '')) < 6 then raise exception 'Das Passwort braucht mindestens 6 Zeichen.'; end if;
  if octet_length(p_password) > 72 then raise exception 'Das Passwort ist zu lang (höchstens 72 Zeichen).'; end if;
  update wl_accounts set pass_hash = crypt(p_password, gen_salt('bf', 10)) where id = v_acc;
  delete from wl_sessions where account_id = v_acc and token <> p_token;
end $$;
revoke all on function public.wl_set_password(uuid, text) from public;
grant execute on function public.wl_set_password(uuid, text) to anon, authenticated, service_role;
notify pgrst, 'reload schema';

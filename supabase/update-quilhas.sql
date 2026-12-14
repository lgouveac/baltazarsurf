-- Jogos de quilhas Baltazar (catálogo em js/quilhas.js) no pedido e na proposta.
-- Pode rodar no SQL Editor do Supabase; rodar de novo não estraga nada.
alter table public.leads add column if not exists kit_quilhas text;
alter table public.proposals add column if not exists kit_incluido boolean not null default false;
alter table public.proposals add column if not exists kit_sistema text;
alter table public.proposals add column if not exists kit_preco integer not null default 450;
alter table public.proposals add column if not exists escolha_kit text;

drop function if exists public.accept_proposal(uuid, text, text, text);
create or replace function public.accept_proposal(t uuid, nome text, cores text default null, quilhas text default null, kit text default null)
returns setof public.proposals language sql security definer set search_path = public as $$
  update public.proposals
     set status = 'aceita',
         aceito_em = coalesce(aceito_em, now()),
         aceito_nome = coalesce(aceito_nome, left(nullif(trim(nome), ''), 120)),
         escolha_cores = case when escolhe_cores then coalesce(escolha_cores, left(nullif(trim(cores), ''), 1500)) else escolha_cores end,
         escolha_quilhas = case when escolhe_quilhas then coalesce(escolha_quilhas, left(nullif(trim(quilhas), ''), 400)) else escolha_quilhas end,
         escolha_kit = case when (not kit_incluido or kit_sistema is null or kit_sistema !~ ' · ') and (kit ~ '^(Triquilha|Twin|Twin \+ 1|Quad) · (FCS II|Futures)$' or kit = 'Single fin · Caixa US')
                            then coalesce(escolha_kit, kit) else escolha_kit end
   where id = t and status in ('enviada','aceita')
  returning *;
$$;
revoke all on function public.accept_proposal(uuid, text, text, text, text) from public;
grant execute on function public.accept_proposal(uuid, text, text, text, text) to anon, authenticated;

notify pgrst, 'reload schema';

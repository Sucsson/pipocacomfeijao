-- 16/12/2026 (André, docs/historias.md): página /historias, a porta de entrada vinda do Instagram.
-- Cada e-mail deixado na vitrine (para revelar a 2ª história, guardar uma avaliação, salvar ou assinar) vira um lead,
-- com a história e a ação. Uma linha por ação (a mesma pessoa pode aparecer mais de uma vez). Não apaga nada. Pode rodar mais de uma vez.
create table if not exists public.historias_leads (
  id         bigserial primary key,
  email      text not null,
  historia   text,                 -- id da história (functions/_historias.js)
  acao       text not null check (acao in ('revelar', 'gostei', 'nao_gostei', 'salvar', 'assinar')),
  origem     text not null default 'historias',
  src        text,                 -- origem da 1ª visita (instagram, whatsapp…)
  sid        text,                 -- navegador (o mesmo das Métricas)
  created_at timestamptz not null default now()
);
create index if not exists historias_leads_email_idx on public.historias_leads (email);
create index if not exists historias_leads_created_idx on public.historias_leads (created_at);
alter table public.historias_leads enable row level security; -- sem políticas: só o servidor acessa
grant all on public.historias_leads to service_role;
grant usage, select on sequence public.historias_leads_id_seq to service_role;
notify pgrst, 'reload schema';

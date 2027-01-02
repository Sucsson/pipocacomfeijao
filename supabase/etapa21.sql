-- 01/01/2027: pedidos de assinatura com o cartão no site (pedido do André).
-- Cada tentativa é anotada ANTES de chamar o Mercado Pago. Serve para: não abrir dois pedidos ao mesmo tempo para a mesma
-- pessoa (índice único) e descobrir de quem é a assinatura quando a resposta do Mercado Pago se perde. Sem nenhum dado do cartão.
-- Não apaga nada. Pode rodar mais de uma vez.
create table if not exists public.cartao_pedidos (
  ref uuid primary key,                -- vai no external_reference da assinatura
  created_at timestamptz not null default now(),
  email text not null,
  plano text not null,
  status text not null default 'aberto' check (status in ('aberto', 'aprovado', 'recusado', 'erro', 'sem_resposta')),
  preapproval_id text
);
create unique index if not exists cartao_pedidos_aberto_idx on public.cartao_pedidos (email) where status = 'aberto';
create index if not exists cartao_pedidos_email_idx on public.cartao_pedidos (email, created_at desc);
alter table public.cartao_pedidos enable row level security;
-- sem políticas: só o servidor (service_role) lê e grava
revoke all on public.cartao_pedidos from anon, authenticated;
grant all on public.cartao_pedidos to service_role;
notify pgrst, 'reload schema';

-- 01/01/2027 (2): o caminho pelo Mercado Pago também anota o pedido ('checkout' = página aberta, ainda sem pagamento),
-- e teste = feito pelo link de teste.
alter table public.cartao_pedidos add column if not exists teste boolean not null default false;
alter table public.cartao_pedidos drop constraint if exists cartao_pedidos_status_check;
alter table public.cartao_pedidos add constraint cartao_pedidos_status_check check (status in ('aberto', 'aprovado', 'recusado', 'erro', 'sem_resposta', 'checkout'));
notify pgrst, 'reload schema';

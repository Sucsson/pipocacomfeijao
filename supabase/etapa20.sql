-- 30/12/2026: "Fale conosco" (pedido do André): conversa entre o assinante e a equipe, separada por assunto.
-- O assinante escreve no site; o dono lê e responde no Painel (Comunidade › Fale conosco).
-- Não apaga nada. Pode rodar mais de uma vez.
create table if not exists public.contact_messages (
  id bigserial primary key,
  created_at timestamptz not null default now(),
  email text not null,                 -- de quem é a conversa (sempre o assinante)
  de text not null check (de in ('pessoa', 'equipe')),
  assunto text not null,
  detalhe text,
  msg text not null check (char_length(msg) <= 2000),
  status text not null default 'nova' check (status in ('nova', 'respondida', 'resolvida')), -- só vale para de = 'pessoa'
  lida_at timestamptz                  -- quando o assinante viu a resposta da equipe
);
create index if not exists contact_messages_email_idx on public.contact_messages (email, created_at desc);
create index if not exists contact_messages_status_idx on public.contact_messages (status, created_at desc);
alter table public.contact_messages enable row level security;
-- sem políticas: só o servidor (service_role) lê e grava
revoke all on public.contact_messages from anon, authenticated;
grant all on public.contact_messages to service_role;
grant usage, select on sequence public.contact_messages_id_seq to service_role;
notify pgrst, 'reload schema';

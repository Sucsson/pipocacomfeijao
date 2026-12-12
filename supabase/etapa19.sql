-- 12/12/2026 (André, docs/monetizacao-recuperacao.md): crédito promocional de recuperação.
-- Quem completa a Maratona (3 ingressos) e não assina em 5 dias recebe UMA vez 1 crédito para um sorteio personalizado,
-- válido por 7 dias, e um e-mail avisando. Uma linha por pessoa (a chave é o e-mail): nunca concede duas vezes.
-- Conceder e usar são UPDATEs condicionais (ex.: só usa se used_at ainda está vazio e não venceu): seguro contra
-- rodadas repetidas, várias abas e cliques duplos. Não apaga nada. Pode rodar mais de uma vez.
create table if not exists public.promo_credits (
  email          text primary key,
  maratona_at    timestamptz not null default now(), -- quando resgatou o 3º ingresso (início da contagem de 5 dias)
  grupo          text check (grupo in ('bonus', 'controle')), -- controle = elegível que não recebe (só se o grupo de controle estiver ligado)
  granted_at     timestamptz,                        -- crédito concedido
  expires_at     timestamptz,                        -- vence 7 dias depois da concessão
  email_at       timestamptz,                        -- e-mail enviado (só para quem aceitou receber e-mails)
  opened_at      timestamptz,                        -- abriu o e-mail (imagem de rastreio; alguns aplicativos não contam)
  clicked_at     timestamptz,                        -- chegou ao site pelo botão do e-mail
  used_at        timestamptz,                        -- usou o crédito
  used_title     text,                               -- filme sorteado
  custo_usd      numeric(10, 5),                     -- custo da IA nesse sorteio
  converted_at   timestamptz,                        -- assinou (primeira vez que a rotina viu a assinatura ativa)
  converted_fase text check (converted_fase in ('antes', 'depois')), -- antes = nos 5 dias; depois = depois do 5º dia
  skipped        text                                -- motivo de não conceder (dono)
);
create index if not exists promo_credits_maratona_idx on public.promo_credits (maratona_at);
alter table public.promo_credits enable row level security; -- sem políticas: só o servidor acessa
grant all on public.promo_credits to service_role;
notify pgrst, 'reload schema';

create table if not exists public.analyses (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users (id) on delete cascade,
    filename text not null,
    ats_score double precision not null default 0,
    keyword_match double precision not null default 0,
    missing_keywords jsonb not null default '[]'::jsonb,
    created_at timestamptz not null default now(),
    analysis_result jsonb not null
);

create index if not exists analyses_user_created_at_idx
    on public.analyses (user_id, created_at desc);

alter table public.analyses enable row level security;

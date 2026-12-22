create table if not exists taste_profiles(user_id uuid primary key references auth.users on delete cascade, data jsonb not null default '{}', updated_at timestamptz default now());
create table if not exists ratings(user_id uuid references auth.users on delete cascade, title_id text, score int check (score between 1 and 5), primary key(user_id,title_id));
alter table taste_profiles enable row level security;
alter table ratings enable row level security;
create policy "own profile" on taste_profiles for all using (auth.uid()=user_id) with check (auth.uid()=user_id);
create policy "own ratings" on ratings for all using (auth.uid()=user_id) with check (auth.uid()=user_id);
create or replace view title_ratings as select title_id, count(*) n, avg(score) avg from ratings group by title_id;
grant select on title_ratings to anon, authenticated;

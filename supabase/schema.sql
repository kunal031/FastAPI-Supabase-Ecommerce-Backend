create extension if not exists "pgcrypto";

create table if not exists public.products (
    id uuid primary key default gen_random_uuid(),
    name text not null,
    description text,
    price numeric(10, 2) not null check (price > 0),
    inventory integer not null default 0 check (inventory >= 0),
    image_url text,
    created_at timestamptz not null default now()
);

create table if not exists public.cart_items (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    product_id uuid not null references public.products(id) on delete cascade,
    quantity integer not null check (quantity > 0),
    created_at timestamptz not null default now(),
    unique (user_id, product_id)
);

create table if not exists public.orders (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    status text not null default 'pending',
    total_amount numeric(10, 2) not null check (total_amount >= 0),
    shipping_address text not null,
    created_at timestamptz not null default now()
);

create table if not exists public.order_items (
    id uuid primary key default gen_random_uuid(),
    order_id uuid not null references public.orders(id) on delete cascade,
    product_id uuid not null references public.products(id),
    quantity integer not null check (quantity > 0),
    unit_price numeric(10, 2) not null check (unit_price > 0)
);

alter table public.products enable row level security;
alter table public.cart_items enable row level security;
alter table public.orders enable row level security;
alter table public.order_items enable row level security;

create policy "Anyone can view products"
on public.products for select
using (true);

create policy "Users can manage their cart"
on public.cart_items for all
using (auth.uid() = user_id)
with check (auth.uid() = user_id);

create policy "Users can view their orders"
on public.orders for select
using (auth.uid() = user_id);

create policy "Users can create their orders"
on public.orders for insert
with check (auth.uid() = user_id);

create policy "Users can view their order items"
on public.order_items for select
using (
    exists (
        select 1 from public.orders
        where orders.id = order_items.order_id
        and orders.user_id = auth.uid()
    )
);

insert into public.products (name, description, price, inventory, image_url)
values
    ('Wireless Headphones', 'Noise-isolating over-ear headphones.', 79.99, 25, null),
    ('Travel Backpack', 'Durable 30L everyday backpack.', 59.00, 40, null),
    ('Desk Lamp', 'Dimmable LED lamp for focused work.', 34.50, 30, null)
on conflict do nothing;

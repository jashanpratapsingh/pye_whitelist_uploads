# Fix: Invalid Supabase API Key Error

## The Problem

You're getting `SupabaseException: Invalid API key` because you're using the **wrong type of key**.

## What You Have

Your `.env` file has:
```
SUPABASE_KEY=sb_secret_FSsKI7tDWUc9iTKX8D9atQ_5Se0LAbW
```

This is a **SECRET key** (starts with `sb_secret_`), but the bot needs the **ANON/PUBLIC key**.

## The Solution

You need to get the **anon public key** from Supabase:

### Step-by-Step:

1. **Go to Supabase Dashboard**
   - Open https://supabase.com/dashboard
   - Select your project

2. **Navigate to API Settings**
   - Click **Settings** (gear icon) in left sidebar
   - Click **API**

3. **Find the Anon Public Key**
   - Look for the **API Keys** section
   - You'll see two keys:
     - `anon` `public` ← **Use this one!**
     - `service_role` `secret` ← Don't use this

4. **Copy the Anon Key**
   - The anon key looks like: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InZsd3B6bm5uZ29ycGpqeW9udGJyIiwicm9sZSI6ImFub24iLCJpYXQiOjE3MT...`
   - It's a **long JWT token** starting with `eyJ`
   - Copy the **entire key** (it's very long)

5. **Update Your .env File**
   ```env
   SUPABASE_URL=https://vlwpznnngorpjjyontbr.supabase.co
   SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InZsd3B6bm5uZ29ycGJyIiwicm9sZSI6ImFub24iLCJpYXQiOjE3MT...
   ```

## Key Differences

| Key Type | Starts With | Use Case | Where to Find |
|----------|-------------|----------|---------------|
| **Anon Public** | `eyJ` | Client-side apps, bots | Settings → API → `anon` `public` |
| **Service Role** | `eyJ` | Server-side only | Settings → API → `service_role` `secret` |
| **Secret Key** | `sb_secret_` | Newer format | Not for client libraries |

## Verification

After updating your `.env` file:

1. The key should start with `eyJ`
2. The key should be very long (hundreds of characters)
3. It should be labeled as `anon` `public` in Supabase dashboard

## Test It

Run the bot again:
```bash
python bot.py
```

If you still get an error, the script will now give you a clearer error message explaining what's wrong.

## Security Note

- ✅ The **anon public key** is safe to use in client applications
- ❌ The **service_role secret key** should NEVER be used in client code
- ✅ The anon key has limited permissions (good for security)


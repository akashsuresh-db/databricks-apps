# Quick Start: Deploy to Databricks in 5 Minutes

This is a condensed guide to get your chatbot running in Databricks as quickly as possible.

## Prerequisites Checklist

- [ ] Databricks workspace with Apps enabled
- [ ] Databricks CLI installed (`pip install databricks-cli`)
- [ ] Databricks personal access token
- [ ] Genie Space ID from your workspace

## Step-by-Step Deployment

### 1. Configure Databricks CLI (1 minute)

```bash
databricks configure --token
```

Enter:
- **Host**: `https://your-workspace.cloud.databricks.com`
- **Token**: (paste your access token)

### 2. Get Your Genie Space ID (1 minute)

In Databricks:
1. Go to **Genie** in the sidebar
2. Open your Genie Space
3. Copy the Space ID from the URL: `/genie/spaces/{SPACE_ID}`

### 3. Package the App (1 minute)

```bash
cd /path/to/databricks-apps
./deploy.sh package
```

This creates `databricks-genie-chatbot.zip`

### 4. Deploy to Databricks (2 minutes)

```bash
# Deploy the app
databricks apps deploy databricks-genie-chatbot --source-code-path .

# Set your Genie Space ID
databricks apps update databricks-genie-chatbot \
  --env DATABRICKS_GENIE_SPACE_ID=your-space-id-here
```

### 5. Access Your App

```bash
# Get the app URL
databricks apps get databricks-genie-chatbot
```

Look for the `url` field in the output, or visit:
```
https://your-workspace.cloud.databricks.com/apps/databricks-genie-chatbot
```

## One-Command Deployment (Alternative)

```bash
# Using the deployment script
./deploy.sh all

# Then set Genie Space ID
databricks apps update databricks-genie-chatbot \
  --env DATABRICKS_GENIE_SPACE_ID=your-space-id-here
```

## Verify It's Working

```bash
# Check status
databricks apps get databricks-genie-chatbot

# View logs
databricks apps logs databricks-genie-chatbot --tail 50
```

## Troubleshooting Quick Fixes

### App won't start
```bash
# Check logs
databricks apps logs databricks-genie-chatbot --tail 100

# Common fix: Set Genie Space ID
databricks apps update databricks-genie-chatbot \
  --env DATABRICKS_GENIE_SPACE_ID=your-space-id
```

### "Connection Failed" in UI
1. Verify Genie Space ID is set correctly
2. Check app has permission to access Genie Space
3. Restart the app:
   ```bash
   databricks apps restart databricks-genie-chatbot
   ```

### Can't access app URL
- Check app status is "RUNNING"
- Verify you're logged into Databricks workspace
- Check IP access lists if configured

## Next Steps

- ✅ Test the chatbot with sample queries
- ✅ Configure Genie Space permissions
- ✅ Share app URL with team members
- ✅ Set up monitoring and alerts

## Update the App

After making changes:

```bash
./deploy.sh all
```

Or manually:
```bash
databricks apps deploy databricks-genie-chatbot --source-code-path .
```

---

**That's it! You should now have a working chatbot in Databricks.**

For more detailed information, see [DEPLOYMENT.md](DEPLOYMENT.md).


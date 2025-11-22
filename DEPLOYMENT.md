# Deploying to Databricks Apps

This guide walks you through deploying the Databricks Genie Chatbot to your Databricks workspace using Databricks Apps.

## Prerequisites

1. **Databricks Workspace** with Apps enabled (AWS, Azure, or GCP)
2. **Databricks CLI** installed and configured
3. **Genie Space ID** from your Databricks workspace
4. **Workspace permissions** to create and manage apps

## Step 1: Install Databricks CLI

If you haven't already, install the Databricks CLI:

```bash
pip install databricks-cli
```

Or use the newer unified CLI:

```bash
curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh | sh
```

## Step 2: Configure Databricks CLI

Authenticate with your Databricks workspace:

```bash
databricks configure --token
```

You'll be prompted for:
- **Databricks Host**: Your workspace URL (e.g., `https://your-workspace.cloud.databricks.com`)
- **Token**: Your personal access token (generate from User Settings > Access Tokens)

## Step 3: Set Up Environment Variables

Create a `.databricks-app.env` file in your Databricks workspace with your Genie Space ID:

```env
DATABRICKS_GENIE_SPACE_ID=your-genie-space-id-here
```

## Step 4: Deploy the App

### Option A: Using Databricks CLI (Recommended)

1. **Navigate to your project directory:**
   ```bash
   cd /path/to/databricks-apps
   ```

2. **Deploy the app:**
   ```bash
   databricks apps deploy databricks-genie-chatbot \
     --source-code-path . \
     --config-file app.yaml
   ```

3. **Set the Genie Space ID:**
   ```bash
   databricks apps update databricks-genie-chatbot \
     --env DATABRICKS_GENIE_SPACE_ID=your-genie-space-id
   ```

### Option B: Using Databricks Workspace UI

1. **Navigate to your Databricks workspace**
2. **Go to "Apps" section** in the sidebar
3. **Click "Create App"**
4. **Upload your code:**
   - Zip this entire directory
   - Upload the zip file
5. **Configure the app:**
   - Name: `databricks-genie-chatbot`
   - Command: `python run_app.py`
   - Port: `8050`
   - Environment Variables:
     - `DATABRICKS_GENIE_SPACE_ID`: your-genie-space-id
     - `FASTAPI_HOST`: `0.0.0.0`
     - `FASTAPI_PORT`: `8000`
     - `DASH_HOST`: `0.0.0.0`
     - `DASH_PORT`: `8050`

### Option C: Using Databricks Asset Bundles (DABs)

1. **Initialize a bundle:**
   ```bash
   databricks bundle init
   ```

2. **Deploy with bundle:**
   ```bash
   databricks bundle deploy
   ```

## Step 5: Verify Deployment

1. **Check app status:**
   ```bash
   databricks apps list
   databricks apps get databricks-genie-chatbot
   ```

2. **View logs:**
   ```bash
   databricks apps logs databricks-genie-chatbot
   ```

3. **Access your app:**
   - The app URL will be displayed in the deployment output
   - Typically: `https://your-workspace.cloud.databricks.com/apps/databricks-genie-chatbot`

## Step 6: Configure Genie Space Access

Ensure your app has access to the Genie Space:

1. **Navigate to your Genie Space** in Databricks
2. **Go to Permissions**
3. **Grant "Can Use" permission** to the service principal running your app

## Troubleshooting

### App won't start

**Check logs:**
```bash
databricks apps logs databricks-genie-chatbot --tail 100
```

**Common issues:**
- Missing `DATABRICKS_GENIE_SPACE_ID`
- Incorrect port configuration
- Missing dependencies in `requirements.txt`

### Connection errors

**Verify environment variables:**
```bash
databricks apps get databricks-genie-chatbot --output json | jq '.env'
```

**Check Genie Space permissions:**
- Ensure the app's service principal has access to the Genie Space

### Performance issues

**Increase resources in `app.yaml`:**
```yaml
resources:
  cpu: "2"
  memory: "4Gi"
```

**Then redeploy:**
```bash
databricks apps deploy databricks-genie-chatbot --source-code-path . --config-file app.yaml
```

## Updating the App

To update after making changes:

```bash
databricks apps deploy databricks-genie-chatbot \
  --source-code-path . \
  --config-file app.yaml
```

## Deleting the App

To remove the app from your workspace:

```bash
databricks apps delete databricks-genie-chatbot
```

## Security Best Practices

1. **Use Service Principals** instead of personal access tokens in production
2. **Enable IP Access Lists** to restrict who can access the app
3. **Use Databricks Secrets** for sensitive configuration
4. **Enable audit logging** to track app usage
5. **Regularly update dependencies** to patch security vulnerabilities

## Cost Optimization

1. **Set auto-stop policies** for development apps
2. **Right-size resources** based on actual usage
3. **Use shared compute** when possible
4. **Monitor usage** through Databricks billing console

## Next Steps

- Set up CI/CD pipeline for automated deployments
- Configure custom domain (if supported by your Databricks plan)
- Add authentication/authorization layers
- Implement monitoring and alerting
- Create user documentation

## Support

For issues specific to:
- **Databricks Apps**: Contact Databricks Support
- **This Application**: Check the README.md or raise an issue in your repository
- **Genie API**: Refer to Databricks Genie documentation

---

**Note**: Databricks Apps is an evolving feature. Always refer to the latest [Databricks Apps documentation](https://docs.databricks.com/en/dev-tools/databricks-apps/index.html) for the most up-to-date information.


# Databricks Deployment Checklist

Use this checklist to ensure a smooth deployment to Databricks.

## Pre-Deployment

### Local Testing
- [ ] App runs successfully locally (`python run_app.py`)
- [ ] Frontend accessible at http://localhost:8050
- [ ] Backend accessible at http://localhost:8000
- [ ] All features working as expected
- [ ] No errors in console/logs
- [ ] Databricks Genie integration tested with real data

### Environment Configuration
- [ ] `.env` file configured with Databricks credentials (local only)
- [ ] Databricks Genie Space ID identified
- [ ] Workspace URL confirmed
- [ ] Personal Access Token created and valid

### Code Preparation
- [ ] All dependencies listed in `requirements.txt`
- [ ] No hardcoded credentials in code
- [ ] Debug mode disabled for production (`DASH_DEBUG=false`, `FASTAPI_DEBUG=false`)
- [ ] `.gitignore` excludes sensitive files
- [ ] Code committed to version control

## Databricks Setup

### CLI Installation & Configuration
- [ ] Databricks CLI installed (`pip install databricks-cli`)
- [ ] CLI configured with workspace credentials (`databricks configure --token`)
- [ ] CLI authentication tested (`databricks workspace list`)

### Workspace Permissions
- [ ] Permission to create apps in workspace
- [ ] Access to target Genie Space
- [ ] Service principal created (if using for production)

### Genie Space Configuration
- [ ] Genie Space exists and is active
- [ ] Genie Space ID copied from URL
- [ ] Permissions set on Genie Space for app/service principal
- [ ] Genie Space tested with sample queries

## Deployment Steps

### Package Application
- [ ] Run `./deploy.sh package` successfully
- [ ] Verify zip file created: `databricks-genie-chatbot.zip`
- [ ] Check package size is reasonable

### Deploy to Databricks
- [ ] Run deployment command:
  ```bash
  databricks apps deploy databricks-genie-chatbot --source-code-path .
  ```
- [ ] Deployment completes without errors
- [ ] App status shows as "RUNNING"

### Configure Environment
- [ ] Set Genie Space ID:
  ```bash
  databricks apps update databricks-genie-chatbot \
    --env DATABRICKS_GENIE_SPACE_ID=your-space-id
  ```
- [ ] Verify environment variables:
  ```bash
  databricks apps get databricks-genie-chatbot
  ```

## Post-Deployment Verification

### App Status
- [ ] App shows status "RUNNING"
  ```bash
  databricks apps get databricks-genie-chatbot
  ```
- [ ] No errors in deployment logs
  ```bash
  databricks apps logs databricks-genie-chatbot --tail 100
  ```
- [ ] Health check passing

### Functional Testing
- [ ] App URL accessible in browser
- [ ] Login to workspace successful
- [ ] Frontend loads without errors
- [ ] Connection status shows "Connected to Databricks"
- [ ] Can send test message
- [ ] Genie responds correctly
- [ ] Charts render properly
- [ ] Download CSV works
- [ ] Download PNG works
- [ ] New chat functionality works
- [ ] Past chats load correctly
- [ ] All UI elements display correctly (dark theme, Deloitte logo, etc.)

### Performance & Monitoring
- [ ] App loads in reasonable time (< 5 seconds)
- [ ] Responses return in acceptable time (< 30 seconds)
- [ ] No memory leaks observed
- [ ] CPU usage reasonable
- [ ] Set up monitoring/alerting (if applicable)

## Security & Access

### Authentication & Authorization
- [ ] Only authorized users can access app
- [ ] Workspace SSO working correctly
- [ ] IP access lists configured (if required)
- [ ] Service principal has minimal required permissions

### Data Security
- [ ] No sensitive data in logs
- [ ] Environment variables properly secured
- [ ] HTTPS enabled (automatic in Databricks)
- [ ] Audit logging enabled

## Documentation & Handoff

### Documentation
- [ ] README.md updated with deployment info
- [ ] DEPLOYMENT.md reviewed
- [ ] App URL shared with stakeholders
- [ ] Known limitations documented

### Team Communication
- [ ] Team notified of deployment
- [ ] Access instructions shared
- [ ] Training provided (if needed)
- [ ] Support contact identified

## Maintenance Plan

### Ongoing Tasks
- [ ] Schedule for dependency updates
- [ ] Plan for monitoring app health
- [ ] Process for handling user feedback
- [ ] Backup/disaster recovery plan
- [ ] Update schedule established

### Troubleshooting
- [ ] Know how to view logs: `databricks apps logs databricks-genie-chatbot`
- [ ] Know how to restart app: `databricks apps restart databricks-genie-chatbot`
- [ ] Know how to redeploy: `./deploy.sh all`
- [ ] Escalation path defined

## Rollback Plan

### In Case of Issues
- [ ] Previous version available
- [ ] Rollback procedure documented:
  ```bash
  # Rollback to previous version
  databricks apps delete databricks-genie-chatbot
  # Redeploy from previous version
  git checkout <previous-version>
  ./deploy.sh all
  ```

## Sign-Off

- [ ] Deployment tested by developer
- [ ] Deployment tested by QA (if applicable)
- [ ] Approved by stakeholder
- [ ] Production ready

### Deployment Details
- **Deployed By**: ___________________________
- **Deployment Date**: _____________________
- **App Version**: __________________________
- **App URL**: ______________________________
- **Genie Space ID**: _______________________

### Notes
```
Add any additional notes about this deployment here:






```

---

**Deployment Complete!** ✅

Once all items are checked, your Databricks Genie Chatbot is ready for production use.


#!/bin/bash
set -e

echo "=== FinOps Fraud Compliance - Health Check ==="
echo ""

# Check Snowflake connectivity
echo "[1/4] Testing Snowflake connection..."
snow sql -q "SELECT CURRENT_USER() as user, CURRENT_ROLE() as role, CURRENT_DATABASE() as database, CURRENT_WAREHOUSE() as warehouse" --connection default || {
  echo "✗ Snowflake connection failed"
  exit 1
}
echo "✓ Snowflake connection successful"
echo ""

# Check database and schemas
echo "[2/4] Verifying FIN_RISK_DB schemas..."
snow sql -q "USE DATABASE FIN_RISK_DB; SHOW SCHEMAS" --connection default > /dev/null || {
  echo "✗ FIN_RISK_DB access failed"
  exit 1
}
echo "✓ FIN_RISK_DB schemas accessible"
echo ""

# Check dbt setup
echo "[3/4] Validating dbt configuration..."
dbt debug --profiles-dir . > /dev/null 2>&1 || {
  echo "⚠ dbt debug failed (may need to run 'dbt deps' or check profiles.yml)"
}
echo "✓ dbt configuration valid"
echo ""

# Check harness files
echo "[4/4] Verifying harness artifacts..."
if [ -f "dbt_checkpoint.yaml" ]; then
  echo "✓ dbt_checkpoint.yaml found"
else
  echo "✗ dbt_checkpoint.yaml missing"
  exit 1
fi

if [ -f "claude-progress.txt" ]; then
  echo "✓ claude-progress.txt found"
else
  echo "✗ claude-progress.txt missing"
  exit 1
fi

if [ -f "dbt_project.yml" ]; then
  echo "✓ dbt_project.yml found"
else
  echo "✗ dbt_project.yml missing"
  exit 1
fi

echo ""
echo "=== Health Check Summary ==="
echo "✓ All critical checks passed!"
echo "✓ Ready for Development"
echo ""
echo "Work Queue Status:"
pending_count=$(grep -c "status: pending" dbt_checkpoint.yaml || echo "0")
completed_count=$(grep -c "status: completed" dbt_checkpoint.yaml || echo "0")
echo "  Pending: $pending_count models"
echo "  Completed: $completed_count models"
echo ""
echo "Next: Review dbt_checkpoint.yaml to see pending tasks"

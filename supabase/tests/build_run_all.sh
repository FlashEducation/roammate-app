#!/bin/sh
# Regenerates run_all.sql: shim, every migration in order, helpers, every test.
set -e
cd "$(dirname "$0")/../.."
{
  echo "\\set ON_ERROR_STOP on"
  echo "\\pset pager off"
  echo "\\i supabase/tests/00_local_shim.sql"
  for f in $(ls supabase/migrations/*.sql | sort -V); do echo "\\i $f"; done
  echo "\\i supabase/tests/00b_helpers.sql"
  for f in $(ls supabase/tests/*_test.sql | sort -V); do echo "\\i $f"; done
} > supabase/tests/run_all.sql
echo "run_all.sql regenerated"

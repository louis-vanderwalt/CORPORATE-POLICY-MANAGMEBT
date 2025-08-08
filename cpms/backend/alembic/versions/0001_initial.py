from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\";")
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('email', sa.String(length=255), nullable=False, unique=True),
        sa.Column('full_name', sa.String(length=255)),
        sa.Column('role', sa.String(length=50), nullable=False),
        sa.Column('org_unit', sa.String(length=100)),
        sa.Column('location', sa.String(length=100)),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true')),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
    )
    op.create_index('ix_users_email', 'users', ['email'])
    op.create_index('ix_users_role', 'users', ['role'])

    op.create_table(
        'policies',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('title', sa.String(length=500), nullable=False),
        sa.Column('short_title', sa.String(length=200)),
        sa.Column('scope', sa.String(length=200)),
        sa.Column('classification', sa.String(length=50), nullable=False),
        sa.Column('tags', postgresql.JSONB(astext_type=sa.Text())),
        sa.Column('version', sa.String(length=50), nullable=False),
        sa.Column('lifecycle_state', sa.String(length=100), nullable=False),
        sa.Column('effective_date', sa.DateTime()),
        sa.Column('review_date', sa.DateTime()),
        sa.Column('jurisdiction_list', postgresql.JSONB(astext_type=sa.Text())),
        sa.Column('related_docs', postgresql.JSONB(astext_type=sa.Text())),
        sa.Column('attachments', postgresql.JSONB(astext_type=sa.Text())),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('author_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('change_summary', sa.Text()),
    )
    op.create_index('ix_policies_title', 'policies', ['title'])
    op.create_index('ix_policies_state', 'policies', ['lifecycle_state'])
    op.create_index('ix_policies_review', 'policies', ['review_date'])

    op.create_table(
        'versions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('policy_id', sa.Integer(), sa.ForeignKey('policies.id'), nullable=False),
        sa.Column('version_number', sa.String(length=50), nullable=False),
        sa.Column('change_set', postgresql.JSONB(astext_type=sa.Text())),
        sa.Column('created_by', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('signed_hash', sa.String(length=128), nullable=False),
        sa.Column('signature_metadata', postgresql.JSONB(astext_type=sa.Text())),
    )
    op.create_index('ix_versions_policy', 'versions', ['policy_id'])
    op.create_index('ix_versions_number', 'versions', ['version_number'])

    op.create_table(
        'workflow_instances',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('policy_id', sa.Integer(), sa.ForeignKey('policies.id'), nullable=False),
        sa.Column('current_step', sa.String(length=100), nullable=False),
        sa.Column('assignees', postgresql.JSONB(astext_type=sa.Text())),
        sa.Column('history', postgresql.JSONB(astext_type=sa.Text())),
        sa.Column('deadline_ts', sa.DateTime()),
        sa.Column('escalation_policy', postgresql.JSONB(astext_type=sa.Text())),
        sa.Column('template_version', sa.String(length=50), nullable=False),
    )

    op.create_table(
        'approvals',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('workflow_id', sa.Integer(), sa.ForeignKey('workflow_instances.id'), nullable=False),
        sa.Column('approver_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('action', sa.String(length=50), nullable=False),
        sa.Column('comment', sa.Text()),
        sa.Column('timestamp', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('e_signature_metadata', postgresql.JSONB(astext_type=sa.Text())),
    )

    op.create_table(
        'training_modules',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('policy_ids', postgresql.JSONB(astext_type=sa.Text())),
        sa.Column('content_id', sa.String(length=100), nullable=False),
        sa.Column('quiz_id', sa.String(length=100)),
        sa.Column('passing_score', sa.Integer(), server_default=sa.text('80')),
        sa.Column('time_to_complete', sa.Integer(), nullable=False),
    )

    op.create_table(
        'attestations',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('policy_id', sa.Integer(), sa.ForeignKey('policies.id'), nullable=False),
        sa.Column('training_module_id', sa.Integer(), sa.ForeignKey('training_modules.id')),
        sa.Column('score', sa.Integer()),
        sa.Column('timestamp', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('device_info', postgresql.JSONB(astext_type=sa.Text())),
        sa.Column('ip_address', sa.String(length=64)),
        sa.Column('geolocation', postgresql.JSONB(astext_type=sa.Text())),
        sa.Column('e_signature', sa.String(length=256), nullable=False),
    )

    op.create_table(
        'audit_logs',
        sa.Column('event_id', sa.Integer(), primary_key=True),
        sa.Column('actor_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('action', sa.String(length=100), nullable=False),
        sa.Column('target_id', sa.String(length=100)),
        sa.Column('details', postgresql.JSONB(astext_type=sa.Text())),
        sa.Column('timestamp', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('signed_hash', sa.String(length=128), nullable=False),
    )
    op.create_index('ix_audit_action', 'audit_logs', ['action'])
    op.create_index('ix_audit_timestamp', 'audit_logs', ['timestamp'])

    op.create_table(
        'compliance_mappings',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('policy_id', sa.Integer(), sa.ForeignKey('policies.id'), nullable=False),
        sa.Column('control_id', sa.String(length=100), nullable=False),
        sa.Column('compliance_status', sa.String(length=50), nullable=False),
        sa.Column('evidence_links', postgresql.JSONB(astext_type=sa.Text())),
    )

    op.create_table(
        'jurisdiction_profiles',
        sa.Column('jurisdiction_code', sa.String(length=50), primary_key=True),
        sa.Column('legal_requirements', postgresql.JSONB(astext_type=sa.Text())),
        sa.Column('retention_min', sa.Integer(), nullable=False),
        sa.Column('retention_max', sa.Integer(), nullable=False),
        sa.Column('signature_requirements', postgresql.JSONB(astext_type=sa.Text())),
    )

    # Enforce append-only on audit_logs via trigger
    op.execute(
        """
        CREATE OR REPLACE FUNCTION prevent_audit_mutation() RETURNS trigger AS $$
        BEGIN
            RAISE EXCEPTION 'audit_logs are append-only';
            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql;
        CREATE TRIGGER audit_logs_no_update BEFORE UPDATE OR DELETE ON audit_logs
        FOR EACH ROW EXECUTE FUNCTION prevent_audit_mutation();
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS audit_logs_no_update ON audit_logs;")
    op.execute("DROP FUNCTION IF EXISTS prevent_audit_mutation();")
    op.drop_table('jurisdiction_profiles')
    op.drop_table('compliance_mappings')
    op.drop_index('ix_audit_timestamp', table_name='audit_logs')
    op.drop_index('ix_audit_action', table_name='audit_logs')
    op.drop_table('audit_logs')
    op.drop_table('attestations')
    op.drop_table('training_modules')
    op.drop_table('approvals')
    op.drop_table('workflow_instances')
    op.drop_index('ix_versions_number', table_name='versions')
    op.drop_index('ix_versions_policy', table_name='versions')
    op.drop_table('versions')
    op.drop_index('ix_policies_review', table_name='policies')
    op.drop_index('ix_policies_state', table_name='policies')
    op.drop_index('ix_policies_title', table_name='policies')
    op.drop_table('policies')
    op.drop_index('ix_users_role', table_name='users')
    op.drop_index('ix_users_email', table_name='users')
    op.drop_table('users')
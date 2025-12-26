"""add oauth and artifacts

Revision ID: 002_add_oauth_and_artifacts
Revises: 001_create_core_tables
Create Date: 2024-12-24 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '002_add_oauth_and_artifacts'
down_revision = '001_create_core_tables'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create artifact_kind enum
    artifact_kind_enum = postgresql.ENUM('EMAIL', 'CAL_EVENT', 'DOC', 'TRANSACTION', name='artifact_kind')
    artifact_kind_enum.create(op.get_bind())

    # Create connections table
    op.create_table('connections',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('provider', sa.String(length=50), nullable=False),
        sa.Column('provider_user_id', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('last_sync_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_connections_user_id'), 'connections', ['user_id'], unique=False)
    op.create_index(op.f('ix_connections_provider'), 'connections', ['provider'], unique=False)

    # Create connection_tokens table
    op.create_table('connection_tokens',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('connection_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('access_token_encrypted', sa.Text(), nullable=False),
        sa.Column('refresh_token_encrypted', sa.Text(), nullable=True),
        sa.Column('token_expiry', sa.DateTime(timezone=True), nullable=True),
        sa.Column('encrypted_fields', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['connection_id'], ['connections.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_connection_tokens_connection_id'), 'connection_tokens', ['connection_id'], unique=False)

    # Create artifacts table
    op.create_table('artifacts',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('provider', sa.String(length=50), nullable=False),
        sa.Column('kind', artifact_kind_enum, nullable=False),
        sa.Column('external_id', sa.Text(), nullable=False),
        sa.Column('title', sa.Text(), nullable=False),
        sa.Column('content_text', sa.Text(), nullable=True),
        sa.Column('content_json', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('occurred_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_artifacts_user_id'), 'artifacts', ['user_id'], unique=False)
    op.create_index(op.f('ix_artifacts_kind'), 'artifacts', ['kind'], unique=False)
    op.create_index(op.f('ix_artifacts_occurred_at'), 'artifacts', ['occurred_at'], unique=False)
    op.create_index('idx_artifact_user_provider', 'artifacts', ['user_id', 'provider'], unique=False)
    op.create_index('idx_artifact_external_id', 'artifacts', ['provider', 'external_id'], unique=False)

    # Create artifact_links table
    op.create_table('artifact_links',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('case_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('artifact_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('reason', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['artifact_id'], ['artifacts.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['case_id'], ['cases.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_artifact_links_case_id'), 'artifact_links', ['case_id'], unique=False)
    op.create_index(op.f('ix_artifact_links_artifact_id'), 'artifact_links', ['artifact_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_artifact_links_artifact_id'), table_name='artifact_links')
    op.drop_index(op.f('ix_artifact_links_case_id'), table_name='artifact_links')
    op.drop_table('artifact_links')
    
    op.drop_index('idx_artifact_external_id', table_name='artifacts')
    op.drop_index('idx_artifact_user_provider', table_name='artifacts')
    op.drop_index(op.f('ix_artifacts_occurred_at'), table_name='artifacts')
    op.drop_index(op.f('ix_artifacts_kind'), table_name='artifacts')
    op.drop_index(op.f('ix_artifacts_user_id'), table_name='artifacts')
    op.drop_table('artifacts')
    
    op.drop_index(op.f('ix_connection_tokens_connection_id'), table_name='connection_tokens')
    op.drop_table('connection_tokens')
    
    op.drop_index(op.f('ix_connections_provider'), table_name='connections')
    op.drop_index(op.f('ix_connections_user_id'), table_name='connections')
    op.drop_table('connections')
    
    sa.Enum(name='artifact_kind').drop(op.get_bind())


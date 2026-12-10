"""Initial AETLN database schema.

Revision ID: 001
Revises:
Create Date: 2026-07-21
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enable pg_trgm for fuzzy search
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("username", sa.String(128), nullable=False, unique=True),
        sa.Column("email", sa.String(256), nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(512), nullable=False),
        sa.Column("role", sa.String(32), nullable=False, server_default="user"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "words",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("word", sa.String(256), nullable=False),
        sa.Column("normalized_word", sa.String(256), nullable=False),
        sa.Column("language", sa.String(16), nullable=False, server_default="ta"),
        sa.Column("status", sa.String(32), nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_words_normalized_word", "words", ["normalized_word"])

    op.create_table(
        "dictionary",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("lemma", sa.String(256), nullable=False),
        sa.Column("word", sa.String(256), nullable=False),
        sa.Column("part_of_speech", sa.String(64)),
        sa.Column("meaning", sa.Text()),
        sa.Column("source_repository", sa.String(128)),
        sa.Column("source_file", sa.String(512)),
        sa.Column("confidence", sa.Float(), nullable=False, server_default="1.0"),
        sa.Column("metadata", postgresql.JSON()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_dictionary_lemma", "dictionary", ["lemma"])
    op.create_index("ix_dictionary_word", "dictionary", ["word"])
    # GIN trigram index for fuzzy search
    op.execute("CREATE INDEX ix_dictionary_lemma_trgm ON dictionary USING GIN (lemma gin_trgm_ops)")

    op.create_table(
        "transformation_rules",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("rule_name", sa.String(256), nullable=False),
        sa.Column("rule_type", sa.String(64), nullable=False),
        sa.Column("pattern", sa.Text(), nullable=False),
        sa.Column("replacement", sa.Text(), nullable=False),
        sa.Column("success_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("failure_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("confidence_score", sa.Float(), nullable=False, server_default="0.5"),
        sa.Column("frequency", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("last_updated", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "lemma_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("original_word", sa.String(256), nullable=False),
        sa.Column("predicted_lemma", sa.String(256), nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("rule_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("grammar_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("dictionary_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("corpus_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("reverse_validation_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("engine_version", sa.String(32), nullable=False, server_default="1.0.0"),
        sa.Column("transformation_path", postgresql.JSON()),
        sa.Column("explanation", sa.Text()),
        sa.Column("timestamp", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_lemma_history_word", "lemma_history", ["original_word"])
    op.create_index("ix_lemma_history_lemma", "lemma_history", ["predicted_lemma"])

    op.create_table(
        "corpus_frequency",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("ngram", sa.String(512), nullable=False),
        sa.Column("ngram_type", sa.String(16), nullable=False),
        sa.Column("frequency", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("normalized_frequency", sa.Float(), nullable=False, server_default="0"),
        sa.Column("source_corpus", sa.String(128)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_corpus_ngram", "corpus_frequency", ["ngram"])

    op.create_table(
        "grammar_patterns",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("pattern_name", sa.String(256), nullable=False),
        sa.Column("part_of_speech", sa.String(64)),
        sa.Column("tense", sa.String(32)),
        sa.Column("person", sa.String(16)),
        sa.Column("gender", sa.String(16)),
        sa.Column("number", sa.String(16)),
        sa.Column("case", sa.String(32)),
        sa.Column("suffix_pattern", sa.String(256)),
        sa.Column("agreement_rules", postgresql.JSON()),
        sa.Column("confidence", sa.Float(), nullable=False, server_default="1.0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "sandhi_rules",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("rule_name", sa.String(256), nullable=False),
        sa.Column("sandhi_type", sa.String(64), nullable=False),
        sa.Column("input_pattern", sa.Text(), nullable=False),
        sa.Column("output_pattern", sa.Text(), nullable=False),
        sa.Column("reverse_pattern", sa.Text()),
        sa.Column("example_before", sa.String(256)),
        sa.Column("example_after", sa.String(256)),
        sa.Column("confidence", sa.Float(), nullable=False, server_default="1.0"),
        sa.Column("priority", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "transformation_memory",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("word", sa.String(256), nullable=False),
        sa.Column("lemma", sa.String(256), nullable=False),
        sa.Column("path_hash", sa.String(64), nullable=False),
        sa.Column("ordered_steps", postgresql.JSON(), nullable=False),
        sa.Column("execution_count", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("average_confidence", sa.Float(), nullable=False, server_default="0"),
        sa.Column("last_used", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_tmem_word_lemma", "transformation_memory", ["word", "lemma"])

    op.create_table(
        "user_corrections",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("original_word", sa.String(256), nullable=False),
        sa.Column("predicted_lemma", sa.String(256), nullable=False),
        sa.Column("correct_lemma", sa.String(256), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True)),
        sa.Column("confidence", sa.Float(), nullable=False, server_default="1.0"),
        sa.Column("notes", sa.Text()),
        sa.Column("processed", sa.Boolean(), server_default="false"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "rule_statistics",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("rule_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("transformation_rules.id"), nullable=False),
        sa.Column("period", sa.String(32), nullable=False),
        sa.Column("total_applications", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("successful_applications", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("failed_applications", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("average_confidence", sa.Float(), nullable=False, server_default="0"),
        sa.Column("examples", postgresql.JSON()),
        sa.Column("recorded_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "confidence_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("rule_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("transformation_rules.id")),
        sa.Column("entity_type", sa.String(32), nullable=False),
        sa.Column("entity_id", sa.String(64), nullable=False),
        sa.Column("confidence_value", sa.Float(), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "context_patterns",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("pattern_type", sa.String(32), nullable=False),
        sa.Column("context_window", postgresql.JSON(), nullable=False),
        sa.Column("target_pos", sa.String(64)),
        sa.Column("frequency", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("confidence", sa.Float(), nullable=False, server_default="0.5"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "evolution_graph_nodes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("state", sa.String(512), nullable=False, unique=True),
        sa.Column("word_id", postgresql.UUID(as_uuid=True)),
        sa.Column("node_type", sa.String(32), nullable=False, server_default="intermediate"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "evolution_graph_edges",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("source_node_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("evolution_graph_nodes.id"), nullable=False),
        sa.Column("target_node_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("evolution_graph_nodes.id"), nullable=False),
        sa.Column("transformation_name", sa.String(256), nullable=False),
        sa.Column("rule_id", postgresql.UUID(as_uuid=True)),
        sa.Column("confidence", sa.Float(), nullable=False, server_default="0.5"),
        sa.Column("execution_time_ms", sa.Float(), nullable=False, server_default="0"),
        sa.Column("frequency", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("timestamp", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("evolution_graph_edges")
    op.drop_table("evolution_graph_nodes")
    op.drop_table("context_patterns")
    op.drop_table("confidence_history")
    op.drop_table("rule_statistics")
    op.drop_table("user_corrections")
    op.drop_table("transformation_memory")
    op.drop_table("sandhi_rules")
    op.drop_table("grammar_patterns")
    op.drop_table("corpus_frequency")
    op.drop_table("lemma_history")
    op.drop_table("transformation_rules")
    op.drop_table("dictionary")
    op.drop_table("words")
    op.drop_table("users")

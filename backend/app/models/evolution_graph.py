"""Evolution graph nodes and edges ORM models."""
import uuid
from datetime import datetime
from sqlalchemy import String, Float, Integer, DateTime, Index, func, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class EvolutionGraphNode(Base):
    __tablename__ = "evolution_graph_nodes"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    state: Mapped[str] = mapped_column(String(512), nullable=False, unique=True)
    word_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), index=True)
    node_type: Mapped[str] = mapped_column(String(32), nullable=False, default="intermediate")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    outgoing_edges: Mapped[list["EvolutionGraphEdge"]] = relationship(
        "EvolutionGraphEdge", foreign_keys="EvolutionGraphEdge.source_node_id", back_populates="source_node"
    )
    incoming_edges: Mapped[list["EvolutionGraphEdge"]] = relationship(
        "EvolutionGraphEdge", foreign_keys="EvolutionGraphEdge.target_node_id", back_populates="target_node"
    )


class EvolutionGraphEdge(Base):
    __tablename__ = "evolution_graph_edges"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_node_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("evolution_graph_nodes.id"), nullable=False
    )
    target_node_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("evolution_graph_nodes.id"), nullable=False
    )
    transformation_name: Mapped[str] = mapped_column(String(256), nullable=False)
    rule_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), index=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.5)
    execution_time_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    frequency: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    source_node: Mapped["EvolutionGraphNode"] = relationship(
        "EvolutionGraphNode", foreign_keys=[source_node_id], back_populates="outgoing_edges"
    )
    target_node: Mapped["EvolutionGraphNode"] = relationship(
        "EvolutionGraphNode", foreign_keys=[target_node_id], back_populates="incoming_edges"
    )

    __table_args__ = (
        Index("ix_edge_source_target", "source_node_id", "target_node_id"),
    )

"""
blockchain.py
-------------
Minimal blockchain implementation for storing prediction hashes.
Includes a mock PBFT (Practical Byzantine Fault Tolerance) consensus layer.
"""

import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import List, Optional


# ── Block ─────────────────────────────────────────────────────────────────────

@dataclass
class Block:
    index:        int
    timestamp:    float
    data:         dict
    previous_hash: str
    hash:         str = field(init=False)

    def __post_init__(self):
        self.hash = self._compute_hash()

    def _compute_hash(self) -> str:
        content = json.dumps({
            "index":         self.index,
            "timestamp":     self.timestamp,
            "data":          self.data,
            "previous_hash": self.previous_hash,
        }, sort_keys=True)
        return hashlib.sha256(content.encode()).hexdigest()

    def to_dict(self) -> dict:
        return {
            "index":         self.index,
            "timestamp":     self.timestamp,
            "data":          self.data,
            "previous_hash": self.previous_hash,
            "hash":          self.hash,
        }


# ── PBFT Mock ─────────────────────────────────────────────────────────────────

class PBFTConsensus:
    """
    Simplified PBFT simulation.
    Rule: block is accepted when at least (2f + 1) nodes agree,
          where f = number of Byzantine (faulty) nodes tolerated.
    """

    def __init__(self, total_nodes: int = 4, faulty_nodes: int = 1):
        self.total_nodes  = total_nodes
        self.faulty_nodes = faulty_nodes
        self.quorum       = 2 * faulty_nodes + 1   # minimum honest votes

    def validate(self, block_hash: str) -> dict:
        """
        Simulate node voting. Each node echoes the hash;
        we count matching votes to decide consensus.
        """
        votes = []
        for node_id in range(self.total_nodes):
            # Simulate that faulty nodes may return a wrong hash
            is_faulty = node_id < self.faulty_nodes
            vote = f"TAMPERED_{node_id}" if is_faulty else block_hash
            votes.append(vote)

        # Count votes matching the proposed hash
        matching = votes.count(block_hash)
        consensus_reached = matching >= self.quorum

        return {
            "total_nodes":       self.total_nodes,
            "faulty_nodes":      self.faulty_nodes,
            "quorum_required":   self.quorum,
            "matching_votes":    matching,
            "consensus_reached": consensus_reached,
        }


# ── Blockchain ────────────────────────────────────────────────────────────────

class Blockchain:
    def __init__(self, nodes: int = 4, faulty: int = 1):
        self.chain:   List[Block]   = []
        self.pbft:    PBFTConsensus = PBFTConsensus(nodes, faulty)
        self._create_genesis()

    def _create_genesis(self):
        genesis = Block(
            index=0,
            timestamp=time.time(),
            data={"message": "Genesis Block"},
            previous_hash="0" * 64,
        )
        self.chain.append(genesis)

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    def add_block(self, data: dict) -> dict:
        """
        Create a new block, run PBFT consensus, and append if accepted.
        Returns a summary dict with block info + consensus result.
        """
        candidate = Block(
            index=len(self.chain),
            timestamp=time.time(),
            data=data,
            previous_hash=self.last_block.hash,
        )

        consensus = self.pbft.validate(candidate.hash)

        if consensus["consensus_reached"]:
            self.chain.append(candidate)
            status = "COMMITTED"
        else:
            status = "REJECTED"

        return {
            "status":    status,
            "block":     candidate.to_dict(),
            "consensus": consensus,
        }

    def is_valid(self) -> bool:
        """Verify integrity of the entire chain."""
        for i in range(1, len(self.chain)):
            cur  = self.chain[i]
            prev = self.chain[i - 1]
            if cur.previous_hash != prev.hash:
                return False
            if cur.hash != cur._compute_hash():
                return False
        return True

    def to_list(self) -> List[dict]:
        return [b.to_dict() for b in self.chain]


# ── Singleton shared across requests ─────────────────────────────────────────
_blockchain_instance: Optional[Blockchain] = None


def get_blockchain() -> Blockchain:
    global _blockchain_instance
    if _blockchain_instance is None:
        _blockchain_instance = Blockchain(nodes=4, faulty=1)
    return _blockchain_instance


# ── CLI demo ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    bc = Blockchain()
    result = bc.add_block({"prediction_hash": "abc123", "risk_level": "High"})
    print(json.dumps(result, indent=2))
    print("Chain valid:", bc.is_valid())
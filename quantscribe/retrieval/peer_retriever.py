"""Fan-out retrieval across multiple BankIndex instances."""

from __future__ import annotations
import numpy as np
from quantscribe.retrieval.bank_index import BankIndex
from quantscribe.logging_config import get_logger

logger = get_logger("quantscribe.retrieval.peer_retriever")


class PeerGroupRetriever:
    def __init__(self, bank_indices: dict[str, BankIndex]):
        self.bank_indices = bank_indices
        logger.info("peer_retriever_init", num_indices=len(bank_indices))

    def retrieve(self, query_vector: np.ndarray, peer_group: list[str], top_k_per_bank: int = 5) -> dict[str, list[dict]]:
        results: dict[str, list[dict]] = {}
        for index_name, bank_index in self.bank_indices.items():
            if bank_index.size == 0:
                continue
            bank_name = bank_index.metadata_store[0].get("bank_name", "")
            if bank_name in peer_group:
                bank_results = bank_index.search(query_vector, top_k=top_k_per_bank)
                results[bank_name] = bank_results
        return results

    def list_available_banks(self) -> list[str]:
        banks = set()
        for bank_index in self.bank_indices.values():
            if bank_index.metadata_store:
                banks.add(bank_index.metadata_store[0].get("bank_name", ""))
        return sorted(banks)
# Retrieval

## Why retrieval is used
Retrieval-augmented generation fetches passages related to a question and puts them in the prompt. It lets a model answer from private or recent documents without being retrained.

## Chunking
Documents are split into chunks before indexing. Chunks that are too large bury the useful sentence, and chunks that are too small lose the context needed to understand it. Splitting at headings keeps one idea together.

## Keyword search with BM25
BM25 scores a passage by the query words it contains. Rare words count for more than common ones, and repeated words give diminishing returns. It also corrects for passage length so long passages do not win by size alone.

## Embedding search
An embedding turns text into a vector so that passages with similar meaning sit close together. It can match a question to a passage that shares no words with it, but it may miss exact codes and part numbers.

## Hybrid search
Hybrid search combines keyword and embedding results. Reciprocal rank fusion is a simple way to merge them: each list contributes a score based on rank, so the raw scores never need to be compared.

## Reranking
A reranker reads the question together with each candidate passage and reorders them. It is slower than the first search, so it is applied only to the top few dozen results.

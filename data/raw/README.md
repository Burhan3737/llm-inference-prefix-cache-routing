# Raw data

Azure LLM inference traces from [Azure/AzurePublicDataset](https://github.com/Azure/AzurePublicDataset)
(CC-BY). Files here are not committed; download them into this folder.

| Trace | Files | Columns |
|---|---|---|
| 2023 (collected Nov 11, 2023) | `AzureLLMInferenceTrace_code.csv`, `AzureLLMInferenceTrace_conv.csv` | `TIMESTAMP`, `ContextTokens`, `GeneratedTokens` |
| 2024 (collected May 10–19, 2024) | `AzureLLMInferenceTrace_code_1week.csv`, `AzureLLMInferenceTrace_conv_1week.csv` | `TIMESTAMP`, `ContextTokens`, `GeneratedTokens` |

The traces contain no prompt text, users or sessions, so prefix labels are generated synthetically.
Cite the paper each dataset page names: Splitwise (ISCA 2024) for 2023, DynamoLLM (HPCA 2025) for 2024.

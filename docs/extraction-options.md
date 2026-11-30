# Choosing the extraction service

The hackathon turns the know-how PDFs into rows with **Fabric AI functions** (notebooks `02` and `03`). Microsoft also offers two document services that a law firm will ask about: **Azure Content Understanding in Foundry Tools** and **Azure Document Intelligence in Foundry Tools**. This note explains why the hackathon uses AI functions and what to consider for production.

## Recommendation

* **For the hackathon, use Fabric AI functions.** They need no Azure resources, run in each participant's own workspace and write straight to the Lakehouse, so the day stays focused on the ontology.
* **For production, consider Azure Content Understanding** to read the know-how documents. It reads Word files directly and returns a confidence score and a source location for every field, which supports review at scale and gives an audit trail back to the page.
* **Keep AI functions for work on table rows**, such as mapping the firm's sectors and markets to NOSLegal in notebook `03`.
* **Use Document Intelligence only for narrow cases:** high volumes of fixed-format forms, or processing that must stay on-premises.

## The three options

* **Fabric AI functions** call a large language model for each row of a pandas or Spark DataFrame, through an endpoint that Fabric provides. There is nothing to set up outside Fabric.
* **Content Understanding** is a managed Azure service that reads documents (and images, audio and video) with generative AI. You define the fields; it returns each value with a confidence score and its location in the source.
* **Document Intelligence** uses models trained for reading documents: prebuilt models for common document types, or custom models trained on labelled examples. Microsoft now presents it as part of the Content Understanding family, for structured documents where consistent, low-latency extraction matters.

## Comparison

| | Fabric AI functions (hackathon) | Content Understanding | Document Intelligence |
|---|---|---|---|
| How it works | A language model call per DataFrame row | Generative AI over the whole document, driven by a field schema | Trained models, no generative AI |
| What you need | A paid Fabric capacity and the tenant setting for Copilot and Azure OpenAI features | An Azure subscription, a Microsoft Foundry resource and your own model deployment | An Azure subscription, a Document Intelligence resource, its key and endpoint |
| Defining the fields | Labels with descriptions, or a JSON schema, in Python | A field schema; each field is extracted, classified or generated. Labelled examples are optional and improve results | Fixed schemas in prebuilt models; custom models need at least five labelled samples |
| Confidence and source location | Not returned: values only | A confidence score (0 to 1) and the page, position and text span for every field | Confidence and location for extracted fields |
| Word files | Not supported: PDF, images and text only, so convert Word first | Read directly (.docx, .doc and other Office formats) | Text and layout only; prebuilt and custom extraction need PDF or images |
| Inferred values, such as a clause position | Yes | Yes | No |
| Text in table rows | Yes (notebook `03`) | No: works on files | No: works on documents |
| Size limits | 50 MB per file | 200 MB and 2,000 pages per file; 1,000 pages a minute per resource | 500 MB and 2,000 pages per file |
| Billing | Fabric capacity, Copilot and AI meter | Per page, plus context tokens, plus model tokens on your own deployment | Per page, by model |
| Where it runs | Fabric's built-in endpoint, or your own Azure OpenAI or Foundry endpoint | Your Azure subscription and region | Your Azure subscription and region, or containers on-premises |

## How the hackathon steps map

| Step | Today | In production |
|---|---|---|
| Notebook `02` part A: 10 fee terms from 38 engagement letters (65 pages) | `ai.extract`, then a check that the quoted fee clause appears in the PDF text | Content Understanding custom analyzer. Confidence sends doubtful fee caps and discounts to a reviewer, and the source location replaces the quote check. Document Intelligence's prebuilt contract model covers general fields such as parties, jurisdictions, contract ID and title; fee terms would need a custom model |
| Notebook `02` part B: clause positions (Standard, Fallback, Walk-away) from 12 precedents (12 pages) | `ai.generate_response` with a JSON schema | Content Understanding, returning the clauses with a position for each. Document Intelligence cannot infer a position |
| Notebook `02` part C: positions agreed and lessons from 18 close-out notes (18 pages) | `ai.generate_response` with a JSON schema | Content Understanding, or keep AI functions |
| Notebook `03`: 11 firm sectors against 80 NOSLegal sectors (880 pairs) and 11 matter markets | `ai.similarity`, `ai.generate_response`, `ai.classify` | Keep AI functions: short text in table rows, not documents |

## What it costs

* **AI functions** are charged to the Fabric capacity under the Copilot and AI meter. The default model, gpt-5-mini, uses 8.40 CU seconds per 1,000 input tokens, 0.84 per 1,000 cached input tokens and 67.23 per 1,000 output tokens. In notebook `02`, `ai.stats` on a result shows the tokens used, and `aifunc.default_conf.progress_bar_mode = "stats"` shows a live CU estimate.
* **Content Understanding** charges per page to read the document (layout: $5 per 1,000 pages), $1 per million context tokens (about 1,000 tokens a page) and the model tokens, which are billed on your own Foundry model deployment.
* **Document Intelligence** charges per page by model, per 1,000 pages: read $1.50, prebuilt models including layout and contract $10, custom extraction $30, custom classification $3.

At hackathon scale, cost doesn't decide it. Notebook `02` sends 95 pages to AI: Content Understanding would cost about $0.57 plus model tokens, and Document Intelligence about $0.95 with prebuilt models or $2.85 with a custom model. For production volumes, measure with representative documents and use the Azure pricing calculator.

*US list prices, checked on 30 November 2026. They change and vary by region and agreement.*

## A production pattern

1. Keep the OneLake shortcut to the SharePoint know-how libraries.
2. From a Fabric notebook or pipeline, send new and changed documents to a Content Understanding custom analyzer that holds the Challenge 2 and 3 fields. Keep its key in Azure Key Vault.
3. Write each value with its confidence score and page to the same `*_ai` review tables.
4. Approve values above a confidence threshold automatically and send the rest to the knowledge team with a link to the passage. Set the threshold by comparing scores with documents the knowledge team has reviewed: there is no universal value.
5. Promote reviewed rows as today (rule R10). The ontology tables, bindings and business rules don't change.
6. Keep AI functions for work on table rows, such as the sector crosswalk and market classification in notebook `03`.
7. Score the analyzer against a reviewed sample before and after every change, as notebook `02` does with the reference extractions.

Before committing to it:

* Build on the generally available API (2025-11-01). Features in the 2026-06-01 preview, such as agentic mode, come without a service-level agreement.
* Choose the model deployment and region with the firm's data residency requirements in mind.
* If the firm wants AI functions to call models in its own Azure subscription, AI functions can use its own Azure OpenAI or Foundry endpoint. Fabric then doesn't charge for the model calls; the Fabric compute that runs the notebook still applies.

## Sources

Microsoft Learn, the Azure pricing pages and the Microsoft Foundry blog, checked on 30 November 2026:

* [Choose the right Foundry Tool for document processing](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/choosing-right-ai-tool)
* [Which Document Intelligence model should I choose?](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/concept/choose-model-feature?view=doc-intel-4.0.0), including a comparison with Content Understanding
* [Content Understanding: confidence, grounding and labelled samples](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/document/analyzer-improvement)
* [Content Understanding service quotas and limits](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/service-limits)
* [Content Understanding pricing explained](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/pricing-explainer) and [Content Understanding pricing](https://azure.microsoft.com/en-gb/pricing/details/content-understanding/)
* [Document Intelligence contract model](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/prebuilt/contract?view=doc-intel-4.0.0) and [custom models](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/train/custom-model?view=doc-intel-4.0.0)
* [Document Intelligence pricing](https://azure.microsoft.com/en-gb/pricing/details/document-intelligence/)
* [Billing for AI functions](https://learn.microsoft.com/en-us/fabric/data-science/ai-functions/billing) and [multimodal input with AI functions](https://learn.microsoft.com/en-us/fabric/data-science/ai-functions/multimodal-overview)
* [Use Foundry Tools with SynapseML in Microsoft Fabric](https://learn.microsoft.com/en-us/fabric/data-science/how-to-use-ai-services-with-synapseml): when to use AI functions and when to use a Foundry Tool
* [Azure Document Intelligence and Azure Content Understanding: a practical guide](https://devblogs.microsoft.com/foundry/choosing-azure-document-intelligence-and-content-understanding/) (Microsoft Foundry blog)

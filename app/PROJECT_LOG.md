# Vocalytics Platform — Project Log

## 📊 Estado Atual do Projeto

**Última Atualização**: 28/01/2026 21:36 (America/Sao_Paulo)

---

## ✅ O QUE JÁ FOI FEITO

### Fase 0: Demo Visual (COMPLETED - 100%)
- [x] Projeto React + TypeScript + Vite configurado
- [x] Sistema de UI com shadcn/ui (Tailwind CSS)
- [x] Animações GSAP com ScrollTrigger
- [x] Landing page responsiva com 5 seções
- [x] Navigation component
- [x] Todos os arquivos de configuração

### Fase 1: Foundation (COMPLETED - 100%)
- [x] Criar diretório `backend/`
- [x] Criar `requirements.txt` com todas as dependências
- [x] Criar `requirements-dev.txt` para desenvolvimento
- [x] Criar `Dockerfile` multi-stage para produção
- [x] Criar estrutura FastAPI (`app/__init__.py`, `app/main.py`, `app/config.py`)
- [x] Criar `docker-compose.yml` com PostgreSQL, Redis, MinIO e Backend
- [x] Criar `.env.example` com todas as variáveis de ambiente
- [x] Criar camada de banco de dados (`app/core/database.py`)
- [x] Criar modelos SQLAlchemy (`app/core/models.py`):
  - VocalTake
  - VocalLine
  - VocalSyllable
  - LyricVariant
- [x] Criar schemas Pydantic (`app/core/schemas.py`)
- [x] Criar API endpoints (`app/api/v1/takes.py`)
- [x] Criar endpoint de upload (`app/api/v1/upload.py`)
- [x] Configurar Alembic para migrações (`backend/alembic/`)
- [x] Health check endpoint funcional

### Fase 2: Audio Processing Pipeline - 100%
- [x] Módulo de ingest (loader, normalizer, segmenter)
- [x] Separação vocal (Spleeter + Demucs com fallback)
- [x] Speech-to-units (WavLM via HuggingFace)

### Fase 3: VMAL Engine - 100%
- [x] Unit grouping (UnitGrouper)
- [x] Duration calculation (DurationNormalizer)
- [x] Stress estimation (StressEstimator)
- [x] Vowel classification (VowelClassifier)
- [x] Line segmentation (LineSegmenter)
- [x] VMAL assembler (VMALAssembler)

**Fase 2.1: Audio Ingest Module (COMPLETA - 100%)**
- [x] Criar `backend/app/ingest/` estrutura
- [x] Implementar `loader.py` com funções:
  - `load_audio()`: Carregar áudio com sr configurável
  - `extract_metadata()`: Extrair duração, sample rate, canais, formato
  - `convert_format()`: Converter para formato/sample rate alvo
- [x] Implementar `normalizer.py` com funções:
  - `normalize_audio()`: Normalização peak/RMS com detecção de clipping
  - `detect_clipping()`: Identificar regiões com clipping
  - `pad_or_trim()`: Ajustar para duração alvo
- [x] Implementar `segmenter.py` com funções:
  - `split_on_silence()`: Dividir em regiões de silêncio
  - `segment_by_duration()`: Segmentação de duração fixa
  - `detect_voiced_regions()`: Detecção voiced/unvoiced baseada em energia

**Fase 2.2: Vocal Separation Module (COMPLETA - 100%)**
- [x] Criar `backend/app/separation/` estrutura
- [x] Implementar `models.py` com:
  - `SeparationModel`: Enum com SPLEETER e DEMUCS
  - `SeparationConfig`: Configuração completa (modelo, fallback, stems, etc.)
  - `SeparationResult`: Objeto de resultado com caminhos, métricas e tempo
- [x] Implementar `separator.py` com:
  - `separate_audio()`: Interface principal para separação
  - `separate_audio_with_fallback()`: Fallback automático Spleeter → Demucs
- [x] Implementar `spleeter.py`:
  - Wrapper para Spleeter (modelo primário)
  - Suporte para 2, 4 ou 5 stems
  - Verificação de arquivos gerados
- [x] Implementar `demucs.py`:
  - Wrapper para Demucs (modelo fallback)
  - Execução via subprocess com timeout
  - Suporte para 2, 4 ou 5 stems
- [x] Implementar `metrics.py` com:
  - `calculate_snr()`: Signal-to-Noise Ratio em dB
  - `calculate_energy_ratio()`: Equilíbrio energético vocal/instrumental
  - `calculate_sdr()`: Signal-to-Distortion Ratio em dB
  - `calculate_spectral_convergence()`: Diferença espectral
- [x] Adicionar dependências ao `requirements.txt`:
  - `spleeter>=2.3.0`
  - `demucs>=4.0.0`

**Fase 2.3: Speech-to-Units Module (COMPLETA - 100%)**
- [x] Criar `backend/app/vocal_units/` estrutura
- [x] Implementar `models.py` com:
  - `ModelType`: Enum com WavLM-base, WavLM-base-plus, WavLM-large
  - `DeviceType`: Enum com AUTO, CPU, CUDA
  - `UnitConfig`: Configuração completa (modelo, device, sample rate, stride, etc.)
  - `UnitFrame`: Unidade com unit_id, t0_ms, t1_ms, duration_ms, confidence
  - `UnitSequence`: Sequência completa com metadados
  - `ExtractionResult`: Wrapper de resultado com sucesso, sequência, erro
- [x] Implementar `extractor.py` com:
  - `extract_units()`: Interface principal para extração de unidades
  - `_get_device()`: Determinação automática de device (GPU/CPU)
  - `_load_model()`: Carregamento de WavLM com cache
  - `_load_audio()`: Carregamento de áudio com resampling automático
  - `_extract_features()`: Extração de features com WavLM
  - `_discretize_units()`: Discretização de features para unidades
- [x] Implementar `utils.py` com:
  - `frames_to_ms()`: Conversão de frames para timestamps em ms
  - `align_timestamps()`: Alinhamento de timestamps ao frame grid
  - `merge_units()`: Fusão de unidades curtas
  - `smooth_confidence()`: Suavização de confidence com média móvel
  - `filter_low_confidence()`: Filtro por threshold de confidence
  - `calculate_unit_density()`: Cálculo de unidades por segundo
- [x] Adicionar dependências ao `requirements.txt`:
  - `torch>=2.1.0`
  - `transformers>=4.36.0`
  - `accelerate>=0.25.0`
  - `huggingface_hub>=0.20.0`

### Documentação
- [x] PLATFORM_ROADMAP.md
- [x] TASKS_MASTER.md
- [x] docs/*.md (api-contract, database-schema, vmal-algorithms, llm-prompts, deployment, development)

---

## ❌ O QUE NÃO FOI FEITO AINDA

### Lyric Generation (Fase 4 - Não Iniciado)
- [ ] Prompt engineering
- [ ] LLM integration
- [ ] Constraint validation
- [ ] Variant generation

### Integração (Fase 5 - Não Iniciado)
- [ ] Backend-Frontend connection
- [ ] WebSocket real-time
- [ ] File upload API

---

## 📋 RESUMO POR FASE (TASKS_MASTER.md)

| Fase | Status | Progresso |
|------|--------|-----------|
| **Fase 0 - Demo Visual** | ✅ Completo | 100% |
| **Fase 1 - Foundation** | ✅ Completo | 100% |
| **Fase 2 - Audio Pipeline** | ✅ Completo | 100% |
| **Fase 3 - VMAL Engine** | ✅ Completo | 100% |
| **Fase 4 - Lyric Generation** | ❌ Não iniciada | 0% |
| **Fase 5 - Integration** | ❌ Não iniciada | 0% |
| **Fase 6 - Polish** | ❌ Não iniciada | 0% |

---

## 🎯 PRÓXIMA TAREFA (Tarefa Immediately)

### Iniciar Fase 4: Lyric Generation

**Objetivo**: Implementar geração de letras baseada em VMAL usando LLM

**Passos**:
1. Prompt engineering (template com restrições de sílabas, estresse, vogais)
2. LLM integration (OpenAI/Anthropic/local)
3. Constraint validation (validar sílabas, estresse, vogais)
4. Variant generation (múltiplas variantes com temperatura)

**Dependências**: openai, anthropic, langchain

---

## 📝 MEMÓRIA DO PROJETO

### Decisões Técnicas Documentadas
- Backend: FastAPI (async, modern Python)
- Database: PostgreSQL
- ORM: SQLAlchemy 2.0
- Frontend: React + TypeScript + Vite
- Styling: Tailwind CSS + shadcn/ui
- Animations: GSAP
- Audio: librosa (análise), soundfile (I/O), torchaudio
- Vocal Separation: Spleeter (primário) + Demucs (fallback)
- Speech-to-Units: WavLM via HuggingFace (GPU-first com fallback CPU)
- VMAL: Heurística baseada em energia+duração

### Resources Salvos
- Paper: 2601.10547 (Speech-to-Units)
- Algoritmos VMAL documentados em `docs/vmal-algorithms.md`
- Prompts LLM documentados em `docs/llm-prompts.md`

### Próximos Passos Imediatos
1. Iniciar Fase 3: VMAL Engine
2. Implementar pipeline completo VMAL
3. Integrar módulos de ingest + separação + speech-to-units + VMAL
4. Iniciar Fase 4: Lyric Generation

---

## 📈 Progresso Total do Projeto

```
████████████████████████████████░░  83% (Fase 0-3)
░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  0% (Fase 4-6)
```

**Status**: Fase 3 (VMAL Engine) completa! Pipeline VMAL completo implementado com grouping, duration, stress, vowel e line segmentation.
**Próximo**: Iniciar Fase 4 - Lyric Generation

---

## 🎉 FASE 3 COMPLETA!

O engine VMAL está 100% implementado:
1. ✅ **Unit Grouper**: Agrupamento de unidades em sílabas baseado em duração, pausas e energia
2. ✅ **Duration Normalizer**: Normalização de durações, marcação de sílabas tied, fusão de sílabas curtas
3. ✅ **Stress Estimator**: Detecção de estresse baseada em energia (60%) + duração (40%)
4. ✅ **Vowel Classifier**: Classificação de vogais baseada em formante F1 (open/mid/closed/neutral)
5. ✅ **Line Segmenter**: Segmentação de linhas baseada em pausas com scoring de confiança
6. ✅ **VMAL Assembler**: Orquestração completa de 7 passos com estatísticas detalhadas

Tudo pronto para começar a Fase 4 (Lyric Generation)!

---

## 📚 VMAL Implementation Details

### Arquivos Criados
```
backend/app/vmal/
├── __init__.py       # Exportações principais
├── models.py         # ProtoSyllable, SyllableWithStress, VocalSyllable, VocalLine, VocalTake, VMALConfig
├── grouper.py        # UnitGrouper.group_units()
├── duration.py       # DurationNormalizer (normalize, mark_tied, merge_short)
├── stress.py         # StressEstimator.estimate_stress()
├── vowel.py          # VowelClassifier.classify_vowels()
├── lines.py          # LineSegmenter.segment_lines()
└── assembler.py      # VMALAssembler.assemble()
```

### Pipeline VMAL (7 Passos)
1. **Unit Grouping**: Agrupa unidades em proto-sílabas baseado em duração, pausas e energy drops
2. **Duration Normalization**: Normaliza durações usando z-score
3. **Stress Estimation**: Calcula estresse usando energia (60%) + duração (40%)
4. **Vowel Classification**: Classifica vogais usando formante F1 via LPC
5. **Tied Syllables**: Marca sílabas com gap < 50ms como tied
6. **Line Segmentation**: Segmenta em linhas com pausas ≥ 400ms
7. **Final Assembly**: Cria VocalTake com estatísticas completas

### Características Implementadas
- ✅ Configuração completa (VMALConfig)
- ✅ Detecção de pausas baseada em energia
- ✅ Classificação de vogais (open/mid/closed/neutral)
- ✅ Detecção de estresse musical (não gramatical)
- ✅ Segmentation de linhas com confiança
- ✅ Estatísticas detalhadas (stress pattern, vowel distribution, energy, etc.)
- ✅ Logging detalhado em cada etapa

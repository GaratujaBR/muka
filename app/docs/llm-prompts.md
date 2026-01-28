# LLM Prompts for Lyric Generation

## Overview

This document contains the prompt templates used for generating lyrics from VMAL output.

**Core Principle**: The LLM is a translator, not a creator. It must not invent rhythm, meter, or stress.

---

## Base Prompt Template

```
You are a lyricist translating vocal structure into singable words.

## VOCAL STRUCTURE (MUST FOLLOW EXACTLY)

Syllable count per line: {syllable_pattern}
Stress pattern (1=stressed, 0=unstressed): {stress_pattern}
Vowel openness per syllable: {vowel_pattern}

## CONSTRAINTS (MANDATORY)

1. EXACT syllable count per line - no exceptions
2. Match stress pattern - stressed syllables must land on stressed positions
3. Maintain vowel openness for singability
4. Do NOT change the rhythm or timing
5. Do NOT add or remove syllables

## STYLE GUIDANCE

Theme: {theme}
Style: {style}
Tone: {tone}

## OUTPUT FORMAT

Provide exactly {line_count} lines. Each line must match the syllable count.

Line 1 ({syl_count_1} syllables, stress: {stress_1}):
Line 2 ({syl_count_2} syllables, stress: {stress_2}):
...

## EXAMPLES

### Example 1
Syllables: [7, 7, 8, 6]
Stress: [[0,1,0,1,0,1,0], [1,0,1,0,1,0,1], [0,1,0,1,0,1,0,1], [1,0,1,0,1,0]]
Theme: nostalgia

Output:
Silver lanes under streetlit rain
You hum the loop I can't unmake
Call it chance—call it chemistry
I'll say it's you

### Example 2
Syllables: [5, 5, 5, 5]
Stress: [[1,0,1,0,1], [0,1,0,1,0], [1,0,1,0,1], [0,1,0,1,0]]
Theme: hope

Output:
Rise up through the dark
Feel the morning break
Hold on to the spark
New paths we will take

## YOUR TURN

Generate lyrics following the structure above.
```

---

## Prompt Builder Implementation

```python
class PromptBuilder:
    """Builds constraint-aware prompts for lyric generation."""
    
    BASE_TEMPLATE = """You are a lyricist translating vocal structure into singable words.

## VOCAL STRUCTURE (MUST FOLLOW EXACTLY)

Syllable count per line: {syllable_pattern}
Stress pattern (1=stressed, 0=unstressed): {stress_pattern}

## CONSTRAINTS (MANDATORY)

1. EXACT syllable count per line - no exceptions
2. Match stress pattern - stressed syllables must land on stressed positions
3. Do NOT change the rhythm or timing
4. Do NOT add or remove syllables

## STYLE GUIDANCE

Theme: {theme}
Style: {style}

## OUTPUT FORMAT

Provide exactly {line_count} lines. Each line must match the syllable count.

{line_specs}

## YOUR TASK

Generate lyrics following the structure above. Output ONLY the lyrics, no explanations.
"""
    
    def __init__(self, config: Optional[dict] = None):
        self.config = config or {}
    
    def build_prompt(
        self,
        vmal_output: VocalTake,
        theme: str = "auto",
        style: str = "poetic",
        tone: str = "neutral"
    ) -> str:
        """
        Build prompt from VMAL output.
        
        Args:
            vmal_output: The VMAL structure to follow
            theme: Song theme (love, loss, hope, etc.) or "auto"
            style: Writing style (poetic, direct, abstract)
            tone: Emotional tone (happy, sad, angry, neutral)
        """
        # Extract patterns from VMAL
        syllable_pattern = self._extract_syllable_pattern(vmal_output)
        stress_pattern = self._extract_stress_pattern(vmal_output)
        vowel_pattern = self._extract_vowel_pattern(vmal_output)
        
        # Auto-generate theme if not provided
        if theme == "auto":
            theme = self._auto_generate_theme(vmal_output)
        
        # Build line specifications
        line_specs = self._build_line_specs(vmal_output)
        
        return self.BASE_TEMPLATE.format(
            syllable_pattern=syllable_pattern,
            stress_pattern=stress_pattern,
            vowel_pattern=vowel_pattern,
            theme=theme,
            style=style,
            tone=tone,
            line_count=len(vmal_output.lines),
            line_specs=line_specs
        )
    
    def _extract_syllable_pattern(self, vmal: VocalTake) -> list[int]:
        """Extract syllable count per line."""
        return [len(line.syllables) for line in vmal.lines]
    
    def _extract_stress_pattern(self, vmal: VocalTake) -> list[list[int]]:
        """Extract stress pattern per line."""
        return [
            [s.stress for s in line.syllables]
            for line in vmal.lines
        ]
    
    def _extract_vowel_pattern(self, vmal: VocalTake) -> list[list[str]]:
        """Extract vowel class pattern per line."""
        return [
            [s.vowel_class for s in line.syllables]
            for line in vmal.lines
        ]
    
    def _auto_generate_theme(self, vmal: VocalTake) -> str:
        """Auto-generate theme based on VMAL characteristics."""
        # Simple heuristic based on stress patterns
        total_syllables = sum(len(line.syllables) for line in vmal.lines)
        stress_ratio = sum(
            s.stress for line in vmal.lines for s in line.syllables
        ) / total_syllables if total_syllables > 0 else 0.5
        
        if stress_ratio > 0.6:
            return "intense emotion"
        elif stress_ratio < 0.4:
            return "contemplation"
        else:
            return "balanced reflection"
    
    def _build_line_specs(self, vmal: VocalTake) -> str:
        """Build line specification strings."""
        specs = []
        for i, line in enumerate(vmal.lines, 1):
            syl_count = len(line.syllables)
            stress = [s.stress for s in line.syllables]
            specs.append(f"Line {i} ({syl_count} syllables, stress: {stress}):")
        return "\n".join(specs)
```

---

## Variant Prompts

### Variant A: Poetic/Abstract

```
Style: Poetic and abstract
Guidance: Use metaphor, imagery, and indirect language. Create atmosphere over narrative.
Examples: "Silver lanes under streetlit rain", "Neon ghosts on midnight streets"
```

### Variant B: Direct/Emotional

```
Style: Direct and emotional
Guidance: Speak plainly about feelings. Use first person. Be vulnerable and honest.
Examples: "I miss you more than words can say", "You feel like home to me"
```

### Variant C: Storytelling

```
Style: Storytelling
Guidance: Tell a mini-story with characters and scenes. Use concrete details.
Examples: "We met at the corner of 5th and Main", "You were wearing that red coat"
```

---

## Temperature Settings

| Variant | Temperature | Purpose |
|---------|-------------|---------|
| A | 0.8 | Creative, poetic |
| B | 0.7 | Balanced, emotional |
| C | 0.9 | Experimental, story |

---

## Few-Shot Examples

```python
FEW_SHOT_EXAMPLES = """
## EXAMPLE 1
Syllables: [7, 7, 8, 6]
Stress: [[0,1,0,1,0,1,0], [1,0,1,0,1,0,1], [0,1,0,1,0,1,0,1], [1,0,1,0,1,0]]
Theme: nostalgia
Style: poetic

Output:
Silver lanes under streetlit rain
You hum the loop I can't unmake
Call it chance—call it chemistry
I'll say it's you

## EXAMPLE 2
Syllables: [5, 5, 5, 5]
Stress: [[1,0,1,0,1], [0,1,0,1,0], [1,0,1,0,1], [0,1,0,1,0]]
Theme: hope
Style: direct

Output:
Rise up through the dark
Feel the morning break
Hold on to the spark
New paths we will take

## EXAMPLE 3
Syllables: [6, 6, 6, 6]
Stress: [[0,1,0,1,0,1], [1,0,1,0,1,0], [0,1,0,1,0,1], [1,0,1,0,1,0]]
Theme: loss
Style: poetic

Output:
Shadows fall where you once stood
Echoes of your voice remain
Empty rooms hold what they could
Memories like autumn rain
"""
```

---

## Constraint Validation Prompt

Used to verify generated lyrics meet constraints:

```
Validate that these lyrics match the given structure:

STRUCTURE:
Syllable count: {expected_syllables}
Stress pattern: {expected_stress}

GENERATED LYRICS:
{generated_lyrics}

TASK:
1. Count syllables in each line
2. Identify stressed syllables
3. Compare to expected structure
4. Return JSON: {"valid": bool, "issues": [str], "syllable_counts": [int]}

OUTPUT ONLY JSON, NO EXPLANATION.
```

---

## Error Recovery Prompt

When initial generation fails constraints:

```
Your previous output did not meet the constraints:

ISSUES:
{validation_issues}

ORIGINAL STRUCTURE:
Syllable count: {syllable_pattern}
Stress pattern: {stress_pattern}

PREVIOUS ATTEMPT:
{previous_lyrics}

TASK:
Rewrite the lyrics to EXACTLY match the syllable count and stress pattern.
Pay special attention to:
{specific_issues}

OUTPUT ONLY THE CORRECTED LYRICS.
```

---

## System Prompts by LLM

### OpenAI GPT-4

```python
SYSTEM_PROMPT = """You are an expert lyricist specializing in writing singable lyrics that match precise rhythmic structures.

Your core principles:
1. NEVER change the given rhythm or syllable count
2. Match stress patterns exactly - stressed words on stressed beats
3. Preserve the vocal's natural flow and feel
4. Create lyrics that are singable and emotionally resonant

You are a translator, not a creator. The voice defines the structure. Your job is to find words that fit."""
```

### Anthropic Claude

```python
SYSTEM_PROMPT = """You are a lyricist who writes words that fit existing vocal melodies.

Rules you must follow:
- Exact syllable count per line is MANDATORY
- Stress patterns must match the vocal stress
- The rhythm is fixed - you cannot change it
- Focus on singability and emotional truth

You are translating sound into language, not creating from scratch."""
```

---

## Prompt Testing

```python
def test_prompt_generation():
    """Test that prompts are generated correctly."""
    builder = PromptBuilder()
    
    # Create mock VMAL
    vmal = VocalTake(
        take_id="test",
        audio_ref="test.wav",
        duration_ms=5000,
        lines=[
            VocalLine(
                line_id="l1",
                line_number=1,
                t0_ms=0,
                t1_ms=2000,
                duration_ms=2000,
                confidence=0.9,
                syllables=[
                    VocalSyllable("s1", 0, 300, 300, 0, 0.3, "open", False, []),
                    VocalSyllable("s2", 300, 700, 400, 1, 0.8, "mid", False, []),
                    VocalSyllable("s3", 700, 1000, 300, 0, 0.4, "closed", False, []),
                    VocalSyllable("s4", 1000, 1400, 400, 1, 0.7, "mid", False, []),
                    VocalSyllable("s5", 1400, 2000, 600, 0, 0.5, "open", False, []),
                ]
            )
        ]
    )
    
    prompt = builder.build_prompt(vmal, theme="love", style="poetic")
    
    assert "Syllable count per line: [5]" in prompt
    assert "Stress pattern" in prompt
    assert "Theme: love" in prompt
    assert "Style: poetic" in prompt
```

---

## Cost Optimization

1. **Caching**: Cache prompts for identical VMAL structures
2. **Batching**: Generate all variants in one call if possible
3. **Model Selection**: Use GPT-3.5 for validation, GPT-4 for generation
4. **Token Limit**: Keep prompts under 2000 tokens

---

## Future Improvements

1. **Multi-language support**: Adapt prompts for different languages
2. **Genre-specific**: Add genre-specific vocabulary and structures
3. **User feedback loop**: Learn from user selections
4. **Rhyme schemes**: Add optional rhyme pattern constraints

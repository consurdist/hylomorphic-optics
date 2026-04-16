#!/bin/bash
# Check progress and show upcoming work

echo "========================================"
echo "Urbit UI Optical Theory Project - Progress Check"
echo "========================================"
echo ""

# Count daily files
DAILY_FILES=$(find daily-work -name "Day-*.md" 2>/dev/null | wc -l)
echo "📅 Days Completed: $DAILY_FILES/84"
echo ""

if [ $DAILY_FILES -eq 0 ]; then
    echo "🚀 No days completed yet. Start with:"
    echo "   ./setup-day.sh 1 1"
    echo ""
    exit 0
fi

# Find latest day
LATEST_DAY=$(find daily-work -name "Day-*.md" | sort -V | tail -1)
DAY_NUMBER=$(echo "$LATEST_DAY" | sed -n 's/.*Day-\([0-9]*\)-.*/\1/p')

if [ -z "$DAY_NUMBER" ]; then
    echo "Could not determine latest day number."
    exit 1
fi

NEXT_DAY=$((DAY_NUMBER + 1))
WEEK_NUMBER=$(( (NEXT_DAY - 1) / 7 + 1 ))
DAY_IN_WEEK=$(( (NEXT_DAY - 1) % 7 + 1 ))

echo "📊 Current Status:"
echo "   Latest completed: Day $DAY_NUMBER"
echo "   Next up: Day $NEXT_DAY (Week $WEEK_NUMBER, Day $DAY_IN_WEEK of week)"
echo ""

echo "📋 Next Day Focus:"
case $WEEK_NUMBER in
    1)
        case $DAY_IN_WEEK in
            1) echo "   Day 1: Install research tools (Jupyter, LaTeX, Zotero, Obsidian sync)" ;;
            2) echo "   Day 2: Build comprehensive bibliography" ;;
            3) echo "   Day 3: Create research question framework" ;;
            4) echo "   Day 4: Set up project documentation structure" ;;
            5) echo "   Day 5: First pass LCARS analysis" ;;
            6) echo "   Day 6: Review existing Urbit UI work" ;;
            7) echo "   Day 7: Weekly synthesis & planning" ;;
        esac
        ;;
    2)
        case $DAY_IN_WEEK in
            1) echo "   Day 8: Snell's Law → Information refraction formalization" ;;
            2) echo "   Day 9: Fermat's Principle → Cognitive path optimization" ;;
            3) echo "   Day 10: Lensmaker's Equation → Interface focus calculation" ;;
            4) echo "   Day 11: Wave optics → Information interference patterns" ;;
            5) echo "   Day 12: Quantum optics → Attention uncertainty principles" ;;
            6) echo "   Day 13: Equation validation through thought experiments" ;;
            7) echo "   Day 14: Weekly synthesis & equation catalog v0.1" ;;
        esac
        ;;
    3)
        case $DAY_IN_WEEK in
            1) echo "   Day 15: Collect all available LCARS reference material" ;;
            2) echo "   Day 16: Quadrant analysis - spatial significance patterns" ;;
            3) echo "   Day 17: Color/size hierarchy extraction" ;;
            4) echo "   Day 18: Emergency/deliberate pattern identification" ;;
            5) echo "   Day 19: Shared function detection algorithms" ;;
            6) echo "   Day 20: Adaptive layout principles" ;;
            7) echo "   Day 21: Weekly synthesis & LCARS pattern library v0.1" ;;
        esac
        ;;
    4)
        case $DAY_IN_WEEK in
            1) echo "   Day 22: Set up Hoon parsing environment" ;;
            2) echo "   Day 23: Develop AST traversal for significance inference" ;;
            3) echo "   Day 24: Test on sample Urbit applications" ;;
            4) echo "   Day 25: Compare with manual significance judgments" ;;
            5) echo "   Day 26: Refine heuristics based on findings" ;;
            6) echo "   Day 27: Create structure-to-style mapping prototype" ;;
            7) echo "   Day 28: Monthly review & Phase 0.5 milestone" ;;
        esac
        ;;
    *)
        echo "   Check Quarter-1-Kanban.md for Week $WEEK_NUMBER details"
        ;;
esac

echo ""
echo "🚀 Next Actions:"
echo "   1. Review completed days in daily-work/"
echo "   2. Check if weekly review needed (end of week)"
echo "   3. Start next day: ./setup-day.sh $NEXT_DAY"
echo ""

# Check for weekly reviews
if [ $DAY_IN_WEEK -eq 7 ] && [ ! -f "weekly-reviews/Week-$WEEK_NUMBER.md" ]; then
    echo "⚠️  WEEKLY REVIEW NEEDED:"
    echo "   It's the end of Week $WEEK_NUMBER. Run weekly review before starting Week $((WEEK_NUMBER + 1))."
    echo ""
fi

# Calculate progress
PROGRESS_PERCENT=$(( (DAY_NUMBER * 100) / 84 ))
echo "📈 Overall Progress: $PROGRESS_PERCENT%"
echo ""

if [ $PROGRESS_PERCENT -lt 25 ]; then
    echo "🌱 Still in early foundation phase. Focus on mathematical groundwork."
elif [ $PROGRESS_PERCENT -lt 50 ]; then
    echo "🏗️  Building theoretical framework. Validate assumptions regularly."
elif [ $PROGRESS_PERCENT -lt 75 ]; then
    echo "⚡ Momentum building. Connect theory to practical implications."
else
    echo "🎯 Final stretch. Synthesize and prepare for implementation."
fi

echo ""
#!/bin/bash
# Setup script for daily work on Urbit UI Optical Theory Project

DATE=$(date +%Y-%m-%d)
DAY_NUMBER=$1
WEEK_NUMBER=$2

if [ -z "$DAY_NUMBER" ]; then
    echo "Usage: ./setup-day.sh <day_number> [week_number]"
    echo "Example: ./setup-day.sh 1 1"
    exit 1
fi

if [ -z "$WEEK_NUMBER" ]; then
    WEEK_NUMBER=$(( (DAY_NUMBER - 1) / 7 + 1 ))
fi

MONTH_NUMBER=$(( (WEEK_NUMBER - 1) / 4 + 1 ))

echo "========================================"
echo "Setting up Day $DAY_NUMBER (Week $WEEK_NUMBER, Month $MONTH_NUMBER)"
echo "Date: $DATE"
echo "Project: Urbit UI Optical Theory"
echo "========================================"
echo ""

# Create daily work file
DAILY_FILE="daily-work/Day-$DAY_NUMBER-$DATE.md"

if [ -f "$DAILY_FILE" ]; then
    echo "Daily file already exists: $DAILY_FILE"
    echo "Opening for editing..."
else
    echo "Creating daily work file: $DAILY_FILE"
    
    # Read the template and replace placeholders
    sed -e "s/_________________/$DATE/g" \
        -e "s/___ of 12/$WEEK_NUMBER of 12/g" \
        -e "s/Month ___/Month $MONTH_NUMBER/g" \
        Daily-Work-Planner.md > "$DAILY_FILE"
    
    echo "Daily file created successfully!"
fi

# Update the main kanban to show today's focus
echo ""
echo "Today's suggested focus from Quarter-1-Kanban:"

case $WEEK_NUMBER in
    1)
        case $DAY_NUMBER in
            1) echo "Day 1: Install research tools (Jupyter, LaTeX, Zotero, Obsidian sync)" ;;
            2) echo "Day 2: Build comprehensive bibliography" ;;
            3) echo "Day 3: Create research question framework" ;;
            4) echo "Day 4: Set up project documentation structure" ;;
            5) echo "Day 5: First pass LCARS analysis" ;;
            6) echo "Day 6: Review existing Urbit UI work" ;;
            7) echo "Day 7: Weekly synthesis & planning" ;;
        esac
        ;;
    2)
        case $((DAY_NUMBER - 7)) in
            1) echo "Day 8: Snell's Law → Information refraction formalization" ;;
            2) echo "Day 9: Fermat's Principle → Cognitive path optimization" ;;
            3) echo "Day 10: Lensmaker's Equation → Interface focus calculation" ;;
            4) echo "Day 11: Wave optics → Information interference patterns" ;;
            5) echo "Day 12: Quantum optics → Attention uncertainty principles" ;;
            6) echo "Day 13: Equation validation through thought experiments" ;;
            7) echo "Day 14: Weekly synthesis & equation catalog v0.1" ;;
        esac
        ;;
    *)
        echo "Check Quarter-1-Kanban.md for Week $WEEK_NUMBER details"
        ;;
esac

echo ""
echo "Next steps:"
echo "1. Review Quarter-1-Kanban.md for this week's plan"
echo "2. Edit $DAILY_FILE to set your specific intentions"
echo "3. Begin morning deep work session"
echo "4. Use the daily tracking sections throughout the day"
echo ""
echo "Good luck with Day $DAY_NUMBER! 🚀"
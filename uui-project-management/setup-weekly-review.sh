#!/bin/bash
# Setup weekly review for completed week

WEEK_NUMBER=$1

if [ -z "$WEEK_NUMBER" ]; then
    echo "Usage: ./setup-weekly-review.sh <week_number>"
    echo "Example: ./setup-weekly-review.sh 1"
    exit 1
fi

REVIEW_FILE="weekly-reviews/Week-$WEEK_NUMBER.md"

if [ -f "$REVIEW_FILE" ]; then
    echo "Weekly review already exists: $REVIEW_FILE"
    echo "Opening for editing..."
    exit 0
fi

# Calculate week dates
START_DAY=$(( (WEEK_NUMBER - 1) * 7 + 1 ))
END_DAY=$(( START_DAY + 6 ))

echo "========================================"
echo "Setting up Weekly Review for Week $WEEK_NUMBER"
echo "Days covered: $START_DAY to $END_DAY"
echo "========================================"
echo ""

# Create review file from template
cp weekly-review-template.md "$REVIEW_FILE"

# Update placeholders
sed -i "s/Week ___ of 12/Week $WEEK_NUMBER of 12/g" "$REVIEW_FILE"
sed -i "s/Month ___/Month $(( (WEEK_NUMBER - 1) / 4 + 1 ))/g" "$REVIEW_FILE"
sed -i "s/___ to ___/Day $START_DAY to Day $END_DAY/g" "$REVIEW_FILE"

echo "Weekly review created: $REVIEW_FILE"
echo ""
echo "📝 Review Preparation Checklist:"
echo "   1. Gather all daily files for Week $WEEK_NUMBER"
echo "   2. Review Quarter-1-Kanban.md for week objectives"
echo "   3. Collect research notes, equations, experiments"
echo "   4. Block 2-3 hours for comprehensive review"
echo ""
echo "💡 Review Questions to Answer:"
echo "   - What were the week's key insights?"
echo "   - What experiments validated/invalidated hypotheses?"
echo "   - What obstacles emerged and how were they overcome?"
echo "   - Is the theory evolving as expected?"
echo "   - What adjustments are needed for next week?"
echo ""
echo "Good luck with your weekly review! 📈"
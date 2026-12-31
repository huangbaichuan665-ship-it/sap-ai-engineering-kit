REPORT zdemo_review.
SELECT COUNT( * ) FROM zdemo_lines INTO @DATA(card_count).
WRITE card_count.

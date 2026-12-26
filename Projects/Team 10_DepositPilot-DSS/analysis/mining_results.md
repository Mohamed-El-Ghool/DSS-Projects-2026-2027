# Lab 5 - The mining half: a tree, and the accuracy trap

41,188 calls, 4,640 subscriptions, so the positive class is **11.27%** of the file. That single number is what makes accuracy useless on its own.

Split: 70/30 stratified, random_state 42 -> 28,831 train, 12,357 test. Features available **before** the call only; `duration` is excluded because Lab 4 showed it is only known after the outcome.

### Depth-3 tree, no leakage

- accuracy: **0.9012** (lazy baseline 0.8874)
- recall on subscribers: **0.1911**  (lazy baseline 0.0000)
- precision on subscribers: 0.7368
- confusion matrix: TP 266, FN 1126, FP 95, TN 10870

```
              precision    recall  f1-score   support

          no       0.91      0.99      0.95     10965
         yes       0.74      0.19      0.30      1392

    accuracy                           0.90     12357
   macro avg       0.82      0.59      0.63     12357
weighted avg       0.89      0.90      0.87     12357
```

### What the tree actually learned

```
|--- nr_employed <= 5087.65
|   |--- never_contacted_no <= 0.50
|   |   |--- contact_telephone <= 0.50
|   |   |   |--- class: 0
|   |   |--- contact_telephone >  0.50
|   |   |   |--- class: 0
|   |--- never_contacted_no >  0.50
|   |   |--- day_of_week_mon <= 0.50
|   |   |   |--- class: 1
|   |   |--- day_of_week_mon >  0.50
|   |   |   |--- class: 1
|--- nr_employed >  5087.65
|   |--- cons_conf_idx <= -46.65
|   |   |--- euribor3m <= 1.53
|   |   |   |--- class: 0
|   |   |--- euribor3m >  1.53
|   |   |   |--- class: 0
|   |--- cons_conf_idx >  -46.65
|   |   |--- month_oct <= 0.50
|   |   |   |--- class: 0
|   |   |--- month_oct >  0.50
|   |   |   |--- class: 1
```

### Depth-3 tree, class_weight='balanced'

- accuracy: **0.8453** (lazy baseline 0.8874)
- recall on subscribers: **0.6106**  (lazy baseline 0.0000)
- precision on subscribers: 0.3829
- confusion matrix: TP 850, FN 542, FP 1370, TN 9595

```
              precision    recall  f1-score   support

          no       0.95      0.88      0.91     10965
         yes       0.38      0.61      0.47      1392

    accuracy                           0.85     12357
   macro avg       0.66      0.74      0.69     12357
weighted avg       0.88      0.85      0.86     12357
```

### Depth-3 tree, `duration` added (the leak)

- accuracy: **0.9098** (lazy baseline 0.8874)
- recall on subscribers: **0.5812**  (lazy baseline 0.0000)
- precision on subscribers: 0.6037
- confusion matrix: TP 809, FN 583, FP 531, TN 10434

```
              precision    recall  f1-score   support

          no       0.95      0.95      0.95     10965
         yes       0.60      0.58      0.59      1392

    accuracy                           0.91     12357
   macro avg       0.78      0.77      0.77     12357
weighted avg       0.91      0.91      0.91     12357
```

## The comparison that matters

| model | accuracy | recall on subscribers | precision on subscribers |
|---|---:|---:|---:|
| lazy baseline (predict 'no') | 0.8874 | 0.0000 | undefined |
| Depth-3 tree, no leakage | 0.9012 | 0.1911 | 0.7368 |
| Depth-3 tree, class_weight='balanced' | 0.8453 | 0.6106 | 0.3829 |
| Depth-3 tree, `duration` added (the leak) | 0.9098 | 0.5812 | 0.6037 |

## Reading it honestly

- The lazy model scores 0.8874 by learning nothing. The honest tree scores 0.9012, which is **higher** than doing nothing.
- On the job the model exists for - finding the customers who will subscribe - the tree catches 266 of the 1392 subscribers in the test set (19.1%), and the lazy model catches none.
- Adding `duration` pushes accuracy to 0.9098, but that number is not available at decision time: you only know how long the call lasted after you made it. This is the same column Lab 4 flagged, and it is why the deployed model excludes it.
- The tree is shallow on purpose. A deeper tree fits the training sample and tells the manager nothing they can repeat out loud.

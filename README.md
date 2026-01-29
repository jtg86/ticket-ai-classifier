IT Support Ticket Classification with Machine Learning
Overview

This project demonstrates a practical machine-learning solution for automatically classifying IT support tickets based on free-text input. The goal is to assist with ticket triage and routing, similar to how requests are handled in real service desk environments.

The focus is on end-to-end ML practice: data design, model training, evaluation, robustness testing, and interpretability — not on using prebuilt AI APIs.

Problem

Manual triage of IT support tickets is time-consuming and inconsistent. Each incoming request must be read and categorized (e.g. Outlook, MFA, Network, Printer), often under time pressure and with incomplete information.

This project addresses the problem:

Given a free-text support request, predict the most likely ticket category.

Data

5,000 synthetic but realistic IT support tickets

Generated using templates and controlled randomization

Includes spelling variations, vague descriptions, and mixed detail levels

No real or sensitive data is used

Each ticket contains a title, description, category label, priority label, and basic metadata.

Approach

Text Representation
Ticket text (title + description) is converted to numerical features using TF-IDF with 1–2 word n-grams.

Model
A multiclass Logistic Regression model is trained to learn statistical patterns in language associated with each category.

Prediction
For unseen tickets, the model outputs a probability distribution across all categories and selects the most likely one.

No rule-based logic is used in training or prediction — all decisions are learned from data.

Evaluation
Standard Test Set

On a clean train/test split of the synthetic dataset, the model achieves near-perfect scores. This is expected due to the structured nature of the generated data and is not presented as a realistic production metric.

Hard Test (Robustness Evaluation)

To evaluate real-world generalization, a separate hard test set was created by deliberately degrading ticket text:

product and service names removed

error codes masked

descriptions shortened and made ambiguous

unrelated “distractor” phrases added

This stress-test simulates noisy, incomplete user input commonly seen in practice.

Hard Test v2 Results (400 tickets):

Accuracy: ~89.7%

Macro F1-score: ~89.9%

These results provide a more honest measure of model performance under realistic conditions.

Model Interpretability

To ensure transparency, the most influential features per category were extracted from the trained model. This analysis shows which words and phrases the model associates with each ticket type, helping explain both correct predictions and common misclassifications.

Interpretability is an important requirement in enterprise and public-sector AI systems.

Is This AI?

Yes. This project uses supervised machine learning, a core subset of AI:

the model learns from labeled examples,

generalizes to unseen input,

and makes probabilistic decisions.

All rule-based logic in this repository is limited to test-time data corruption for evaluation purposes only. No rules are used during training or inference.

Limitations

The dataset is synthetic

Language diversity is lower than in real production data

Categories are fixed and predefined

The model is not deployed

These limitations are explicitly acknowledged and documented.

Conclusion

This project demonstrates a responsible and realistic application of machine learning to IT operations:

controlled data generation

transparent model choice

honest evaluation beyond perfect scores

robustness testing

and explainability

It reflects how ML systems should be built, evaluated, and discussed in professional environments.
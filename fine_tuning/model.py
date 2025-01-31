import numpy as np
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForTokenClassification, TrainingArguments, Trainer, DataCollatorForTokenClassification
from sklearn.model_selection import train_test_split
import torch
from seqeval.metrics import accuracy_score, classification_report
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

def load_conll_data(file_path):
    sentences = []
    current_sentence = {'tokens': [], 'labels': []}
    
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line == '':
                if current_sentence['tokens']:
                    sentences.append(current_sentence)
                    current_sentence = {'tokens': [], 'labels': []}
            else:
                parts = line.split('\t')
                if len(parts) == 2:
                    token, label = parts
                    current_sentence['tokens'].append(token)
                    current_sentence['labels'].append(label)
                else:
                    print(f"Warning: Skipping malformed line: {line}")
    
    if current_sentence['tokens']:
        sentences.append(current_sentence)
    
    return sentences

def prepare_dataset(sentences):
    # Shuffle des données
    np.random.shuffle(sentences)
    
    # Split train/test
    train_data, test_data = train_test_split(sentences, test_size=0.2, random_state=42)
    
    # Convertir en format Dataset de HuggingFace
    train_dataset = Dataset.from_dict({
        'tokens': [s['tokens'] for s in train_data],
        'labels': [s['labels'] for s in train_data]
    })
    test_dataset = Dataset.from_dict({
        'tokens': [s['tokens'] for s in test_data],
        'labels': [s['labels'] for s in test_data]
    })
    
    return train_dataset, test_dataset

def get_unique_labels(dataset):
    labels = set()
    for example in dataset['labels']:
        labels.update(example)
    return sorted(list(labels))

def tokenize_and_align_labels(examples, tokenizer, label2id):
    tokenized_inputs = tokenizer(
        examples['tokens'],
        truncation=True,
        is_split_into_words=True,
        padding=True,
        max_length=128
    )
    
    labels = []
    for i, label in enumerate(examples['labels']):
        word_ids = tokenized_inputs.word_ids(batch_index=i)
        previous_word_idx = None
        label_ids = []
        
        for word_idx in word_ids:  # Correction ici
            if word_idx is None:
                label_ids.append(-100)
            elif word_idx != previous_word_idx:
                label_ids.append(label2id[label[word_idx]])
            else:
                label_ids.append(-100)
            previous_word_idx = word_idx
            
        labels.append(label_ids)
    
    tokenized_inputs['labels'] = labels
    return tokenized_inputs

def main():
    # Chargement des données
    sentences = load_conll_data('train_reformatted.conll')
    train_dataset, test_dataset = prepare_dataset(sentences)
    
    # Préparation des labels
    unique_labels = get_unique_labels(train_dataset)
    label2id = {label: i for i, label in enumerate(unique_labels)}
    id2label = {i: label for label, i in label2id.items()}
    
    # Configuration du modèle et tokenizer
    model_name = "camembert-base"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForTokenClassification.from_pretrained(
        model_name,
        num_labels=len(unique_labels),
        id2label=id2label,
        label2id=label2id
    )
    
    # Tokenisation des datasets
    train_tokenized = train_dataset.map(
        lambda x: tokenize_and_align_labels(x, tokenizer, label2id),
        batched=True,
        remove_columns=train_dataset.column_names
    )
    test_tokenized = test_dataset.map(
        lambda x: tokenize_and_align_labels(x, tokenizer, label2id),
        batched=True,
        remove_columns=test_dataset.column_names
    )
    
    # Configuration de l'entraînement avec des paramètres optimisés
    training_args = TrainingArguments(
        output_dir="./results",
        evaluation_strategy="steps",
        eval_steps=100,
        learning_rate=2e-5,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=16,
        num_train_epochs=3,
        weight_decay=0.01,
        save_strategy="steps",
        save_steps=100,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        logging_dir="./logs",
        logging_steps=50,
        warmup_ratio=0.1,
        gradient_accumulation_steps=2,
        fp16=torch.cuda.is_available(),
        dataloader_pin_memory=True,
        group_by_length=True,
    )
    
    # Initialisation du Trainer avec compute_metrics
    def compute_metrics(pred):
        predictions = pred.predictions.argmax(-1)
        labels = pred.label_ids
        mask = labels != -100
        predictions = predictions[mask]
        labels = labels[mask]
        return {"accuracy": (predictions == labels).mean()}
    
    data_collator = DataCollatorForTokenClassification(tokenizer)
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_tokenized,
        eval_dataset=test_tokenized,
        data_collator=data_collator,  # Ajout du collator
        compute_metrics=compute_metrics,
    )
    
    # Entraînement
    trainer.train()
    
    # Évaluation
    eval_results = trainer.evaluate()
    print(f"Résultats de l'évaluation: {eval_results}")
    
    # Sauvegarde du modèle
    trainer.save_model("./final_model")
    tokenizer.save_pretrained("./final_model")

if __name__ == "__main__":
    main()
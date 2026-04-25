import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau

# =========================
# PARAMETERS
# =========================
img_size = 48
batch_size = 32
epochs = 100  # Increased for better training

# =========================
# DATA GENERATORS
# =========================

# =========================
# DATA GENERATORS (ENHANCED)
# =========================
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=30,  # Increased from 15
    zoom_range=0.25,    # Increased from 0.15
    horizontal_flip=True,
    width_shift_range=0.15,  # Increased from 0.1
    height_shift_range=0.15, # Increased from 0.1
    brightness_range=[0.8, 1.2],  # NEW: Brightness variation
    shear_range=0.15,  # NEW: Shear transformation
    fill_mode='nearest'  # NEW: Better edge handling
)

test_datagen = ImageDataGenerator(rescale=1./255)

# =========================
# LOAD DATA
# =========================
train_data = train_datagen.flow_from_directory(
    'train',
    target_size=(img_size, img_size),
    batch_size=batch_size,
    color_mode='grayscale',
    class_mode='categorical'
)

test_data = test_datagen.flow_from_directory(
    'test',
    target_size=(img_size, img_size),
    batch_size=batch_size,
    color_mode='grayscale',
    class_mode='categorical'
)

print("Train classes:", train_data.class_indices)
print("Test classes:", test_data.class_indices)

# =========================
# CNN MODEL (IMPROVED)
# =========================
model = models.Sequential([
    tf.keras.Input(shape=(48,48,1)),

    layers.Conv2D(32, (3,3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.Dropout(0.25),
    layers.MaxPooling2D(2,2),

    layers.Conv2D(64, (3,3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.Dropout(0.25),
    layers.MaxPooling2D(2,2),

    layers.Conv2D(128, (3,3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.Dropout(0.25),
    layers.MaxPooling2D(2,2),

    layers.Conv2D(256, (3,3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.Dropout(0.25),
    layers.MaxPooling2D(2,2),

    layers.GlobalAveragePooling2D(),  # Better than Flatten()

    layers.Dense(256, activation='relu', kernel_regularizer=tf.keras.regularizers.l2(0.001)),
    layers.Dropout(0.4),

    layers.Dense(128, activation='relu', kernel_regularizer=tf.keras.regularizers.l2(0.001)),
    layers.Dropout(0.3),

    layers.Dense(train_data.num_classes, activation='softmax')
])

# =========================
# COMPILE (IMPROVED)
# =========================
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.0005),  # Lower learning rate
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# =========================
# CALLBACKS (ENHANCED)
# =========================
checkpoint = ModelCheckpoint(
    "best_emotion_model.keras",
    monitor='val_accuracy',
    save_best_only=True,
    verbose=1
)

early_stop = EarlyStopping(
    monitor='val_loss',
    patience=15,
    restore_best_weights=True,
    verbose=1
)

reduce_lr = ReduceLROnPlateau(
    monitor='val_loss',
    factor=0.5,
    patience=5,
    min_lr=0.00001,
    verbose=1
)

# =========================
# TRAIN (WITH ENHANCEMENTS)
# =========================
history = model.fit(
    train_data,
    epochs=epochs,
    validation_data=test_data,
    callbacks=[checkpoint, early_stop, reduce_lr],
    steps_per_epoch=len(train_data),
    validation_steps=len(test_data)
)

# =========================
# PLOT TRAINING HISTORY
# =========================
try:
    import matplotlib.pyplot as plt
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    ax1.plot(history.history['accuracy'], label='Train Accuracy')
    ax1.plot(history.history['val_accuracy'], label='Val Accuracy')
    ax1.set_title('Model Accuracy')
    ax1.set_xlabel('Epoch')
    ax1.set_ylabel('Accuracy')
    ax1.legend()
    ax1.grid()

    ax2.plot(history.history['loss'], label='Train Loss')
    ax2.plot(history.history['val_loss'], label='Val Loss')
    ax2.set_title('Model Loss')
    ax2.set_xlabel('Epoch')
    ax2.set_ylabel('Loss')
    ax2.legend()
    ax2.grid()

    plt.tight_layout()
    plt.savefig('training_history.png')
    plt.show()
    print("📊 Training history plot saved as 'training_history.png'")
except ImportError:
    print("⚠️  matplotlib not installed - skipping plot visualization")
    print("To see plots, install: pip install matplotlib")

print(f"✅ Best Validation Accuracy: {max(history.history['val_accuracy']):.2%}")

# =========================
# SAVE FINAL MODEL
# =========================
model.save("emotion_cnn_final.keras")

print("✅ Training Complete & Model Saved!")
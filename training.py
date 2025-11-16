def main():
    import numpy as np
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Convolution2D, MaxPooling2D, Flatten, Dense, Dropout
    from tensorflow.keras import optimizers
    from tensorflow.keras.preprocessing.image import ImageDataGenerator
    import matplotlib.pyplot as plt
    from tensorflow.keras.utils import Sequence

    # Base path for dataset
    basepath = r"D:/new Project 24-25/Moodi/modi"
    
    # Initializing the CNN
    classifier = Sequential()
    
    # Step 1 - Convolution Layer
    classifier.add(Convolution2D(32, (3, 3), input_shape=(100, 100, 3), activation='relu'))
    
    # Step 2 - Pooling
    classifier.add(MaxPooling2D(pool_size=(2, 2)))
    
    # Adding second convolution layer
    classifier.add(Convolution2D(32, (3, 3), activation='relu'))
    classifier.add(MaxPooling2D(pool_size=(2, 2)))
    
    # Adding third convolution layer
    classifier.add(Convolution2D(64, (3, 3), activation='relu'))
    classifier.add(MaxPooling2D(pool_size=(2, 2)))
    
    # Step 3 - Flattening
    classifier.add(Flatten())
    
    # Step 4 - Full Connection
    classifier.add(Dense(256, activation='relu'))
    classifier.add(Dropout(0.5))
    classifier.add(Dense(9, activation='softmax'))  # Adjust number of classes based on your dataset
    
    # Compiling the CNN
    classifier.compile(
        optimizer=optimizers.SGD(learning_rate=0.01),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    # Initializing the ImageDataGenerators
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        shear_range=0.2,
        zoom_range=0.2,
        horizontal_flip=True
    )
    
    test_datagen = ImageDataGenerator(rescale=1./255)
    
    # Preparing the training and test sets
    training_set = train_datagen.flow_from_directory(
        basepath + '//Training',
        target_size=(100, 100),
        batch_size=32,
        class_mode='categorical'
    )
    
    test_set = test_datagen.flow_from_directory(
        basepath + '//Testing',
        target_size=(100, 100),
        batch_size=32,
        class_mode='categorical'
    )
    
    # Calculate steps per epoch and validation steps
    steps_per_epoch = int(np.ceil(training_set.samples / 32))
    val_steps = int(np.ceil(test_set.samples / 32))
    
    # Train the model
    history = classifier.fit(
        training_set,
        steps_per_epoch=steps_per_epoch,
        epochs=5,
        validation_data=test_set,
        validation_steps=val_steps
    )
    
    # Save the trained model
    classifier.save(basepath + '/moodi_new_model1.h5')
    
    # Evaluate the model
    scores_test = classifier.evaluate(test_set, verbose=1)
    B = "Testing Accuracy: %.2f%%" % (scores_test[1] * 100)
    print(B)
    
    scores_train = classifier.evaluate(training_set, verbose=1)
    C = "Training Accuracy: %.2f%%" % (scores_train[1] * 100)
    print(C)
    
    msg = B + '\n' + C
    
    # Plot accuracy
    plt.plot(history.history['accuracy'])
    plt.plot(history.history['val_accuracy'])
    plt.title('Model Accuracy')
    plt.ylabel('Accuracy')
    plt.xlabel('Epoch')
    plt.legend(['Train', 'Test'], loc='upper left')
    plt.savefig(basepath + "/accuracy.png", bbox_inches='tight')
    plt.show()
    
    # Plot loss
    plt.plot(history.history['loss'])
    plt.plot(history.history['val_loss'])
    plt.title('Model Loss')
    plt.ylabel('Loss')
    plt.xlabel('Epoch')
    plt.legend(['Train', 'Test'], loc='upper left')
    plt.savefig(basepath + "/loss.png", bbox_inches='tight')
    plt.show()

    return msg

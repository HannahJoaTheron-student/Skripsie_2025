# Development of a CNN-Based IoT Image Classification System for Automated Grapevine Leafroll Disease Detection

**BEng Industrial Engineering Thesis at Stellenbosch University**

---

## Project Overview

Grapevine Leafroll Disease (GLD) is difficult to identify from field images because symptoms can resemble nutrient deficiencies and vary across cultivars, as well as between leaf and whole-vine images. Conventional diagnosis relies on expert scouting or laboratory testing, which can be slow, subjective, and costly.

This project developed an **end-to-end machine learning and IoT system** capable of receiving a vineyard image from a user's cellphone, classifying the image for grapevine health, returning the prediction and confidence level, and storing the results for future analysis.

The project covered the complete workflow from **image data preparation and CNN model development through model evaluation and selection, remote deployment, IoT integration, user interaction, and database storage.**

### System Architecture

```text
┌──────────────┐
│    User      │
│  Cellphone   │
└──────┬───────┘
       │ Image
       ▼
┌──────────────┐
│ Telegram Bot │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│   Node-RED   │
│ Orchestration│
└──────┬───────┘
       │ HTTP Request
       ▼
┌──────────────┐
│ Flask Server │
│ Remote CNN   │
└──────┬───────┘
       │ Prediction
       ▼
┌──────────────┐
│   Node-RED   │
└──────┬───────┘
       │
       ├──────────────► Telegram → User
       │
       ▼
┌──────────────┐
│   InfluxDB   │
│ Result Store │
└──────────────┘
```

---

## 1. Image Data Preparation

A dataset of **25,175 labelled vineyard images** was compiled across multiple cultivars and image types.

The dataset represented three health classes:

* **Healthy**
* **Diseased — Leafroll**
* **Other — nutrient deficiency or unrelated plant stress**

Images included both **close-up leaf images and whole-vine images**, creating an additional challenge for classification.

The image dataset was cleaned, standardised, and prepared for model development, with associated image metadata processed alongside the image data.

---

## 2. CNN Model Development

Multiple CNN-based approaches were developed, trained, and evaluated rather than relying on a single model architecture.

### Multiclass Classification

A single model classified each image into:

**Healthy · Leafroll · Other**

### Binary Classification

Separate models classified images as:

**Leafroll · Non-Leafroll**

This approach prioritised disease detection but provided less information about the specific non-diseased condition.

### Hierarchical Classification

A multi-stage approach was also developed:

1. An initial model determined whether the image showed a **leaf or a whole vine**.
2. The image was routed to a specialised classifier trained for that image type.
3. The specialised model predicted the health condition.

This allowed different models to be developed for different image characteristics rather than requiring a single model to handle all image types.

### CNN Architectures

Models were developed using **transfer learning**, primarily with:

* **ResNet50**
* **MobileNetV2**

---

## 3. Model Evaluation & Selection

The different models and classification approaches were compared using a common held-out test set.

Evaluation considered:

* **Accuracy**
* **Diseased-class recall**
* **Macro-F1**
* Computational efficiency
* Deployment requirements
* Routing complexity
* Maintainability

Particular attention was given to **diseased-class recall**, since failing to identify a diseased image is more consequential than simply maximising overall accuracy.

### Final Model

The selected model was **M₁.₃ — a multiclass ResNet50 model**, achieving:

| Metric          |    Result |
| --------------- | --------: |
| Accuracy        | **98.7%** |
| Diseased Recall | **97.9%** |

The hierarchical approach achieved comparable accuracy at **98.4%**, but required sequential inference through multiple models.

The final model was therefore selected based on the overall balance between **predictive performance, computational efficiency, and deployment feasibility**.

---

## 4. Remote Model Deployment

The selected CNN model was deployed as a **remote inference service** using **Python and Flask**.

The system was designed so that the user does not need to run the machine-learning model locally or have specialised hardware. Images are submitted remotely and processed by the deployed model.

The system was tested without GPU acceleration and was able to process images **end-to-end within seconds**.

---

## 5. IoT System Integration

The machine-learning model was integrated into an IoT workflow using **Node-RED** as the central orchestration layer.

The final workflow was:

```text
User
  │
  ▼
Telegram Bot
  │
  ▼
Node-RED
  │
  ▼
Remote Flask CNN Model
  │
  ▼
Node-RED
  │
  ├──────────► InfluxDB
  │
  ▼
Telegram
  │
  ▼
User
```

Node-RED receives the image submitted through Telegram, forwards it to the remote Flask inference server, receives the classification result and confidence level, stores the result, and communicates the prediction back to the user.

---

## 6. User Interface

A **Telegram bot** was developed as the user-facing interface.

The user can:

1. Capture a vineyard image using a cellphone.
2. Submit the image through Telegram.
3. Have the image processed remotely.
4. Receive the predicted grapevine health condition and model confidence.

No local processing or manual intervention is required from the user.

---

## 7. Database & Result Storage

An **InfluxDB database** was integrated into the system to automatically store inference results.

This enables:

* Historical prediction records
* Monitoring of model outputs
* Tracking of classification results
* Future analysis of collected data

The system therefore does not only provide a prediction to the user, but also creates a historical record of system activity and model results.

---

## 8. End-to-End System Testing

The completed system was tested as an **integrated workflow**, rather than evaluating the CNN in isolation.

Testing considered:

* **Classification accuracy**
* **Disease detection performance**
* **Processing speed**
* **End-to-end functionality**
* Correct association between submitted images and returned predictions
* Reliability of communication between system components
* Successful storage of inference results

The final system was able to accept an image captured in the vineyard, process it remotely, and return the prediction to the user **within seconds**.

---

## Technologies

| Category                  | Technologies                                     |
| ------------------------- | ------------------------------------------------ |
| **Programming & Data**    | Python · Excel · JupyterLab                      |
| **Machine Learning**      | CNN · ResNet50 · MobileNetV2 · Transfer Learning |
| **IoT & Integration**     | Node-RED · MQTT · Telegram Bot & API             |
| **Deployment & Systems**  | Linux · Flask · Virtual Machine · Jetson Nano    |
| **Database & Monitoring** | InfluxDB                                         |

---

## Key Engineering Contributions

This project involved the design and integration of multiple technical components into a single operational system:

* **Machine Learning:** Developed and evaluated multiple CNN classification strategies.
* **Data Engineering:** Prepared and standardised a 25,175-image dataset for model development.
* **Model Selection:** Compared models using predictive performance and deployment considerations.
* **System Architecture:** Designed the communication architecture between the user interface, IoT layer, inference server, and database.
* **Remote Deployment:** Deployed the selected CNN as a Flask-based inference service.
* **IoT Integration:** Connected machine-learning inference to a Node-RED workflow using MQTT and APIs.
* **User Interaction:** Developed a Telegram-based interface for remote image submission and prediction retrieval.
* **Data Storage:** Integrated InfluxDB for automated storage of model inference results.
* **System Testing:** Tested the complete workflow from image submission through to prediction and database storage.

---

## Final Outcome

The project resulted in a **fully operational, remotely accessible ML and IoT system**, rather than a standalone classification model.

The final solution integrates **image data processing, CNN-based machine learning, model evaluation, remote deployment, IoT workflow automation, user interaction, and database storage** into a single end-to-end application for automated grapevine disease detection.

The system demonstrates how machine learning can be combined with lightweight IoT infrastructure to provide **rapid, data-driven, and remotely accessible disease detection in vineyard environments.**

---

### Project Type

**BEng Industrial Engineering Thesis**
**Focus:** Machine Learning · IoT · Computer Vision · Systems Integration · Remote Deployment

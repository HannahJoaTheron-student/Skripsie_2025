import torch
import torch.nn as nn
from torchvision import models

class LeafDiseaseModel(nn.Module):
    def __init__(self, num_classes=3):
        super(LeafDiseaseModel, self).__init__()
        # Directly use ResNet as the model, not wrapped in self.resnet or self.convnet
        resnet = models.resnet50(weights=None)
        num_features = resnet.fc.in_features
        resnet.fc = nn.Linear(num_features, num_classes)

        # Register the resnet layers directly into this class
        # so their keys match the saved state dict exactly
        for name, module in resnet.named_children():
            self.add_module(name, module)

    def forward(self, x):
        # manually reproduce ResNet forward pass
        x = self.conv1(x)
        x = self.bn1(x)
        x = self.relu(x)
        x = self.maxpool(x)

        x = self.layer1(x)
        x = self.layer2(x)
        x = self.layer3(x)
        x = self.layer4(x)

        x = self.avgpool(x)
        x = torch.flatten(x, 1)
        x = self.fc(x)
        return x
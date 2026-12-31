using UnityEditor;
using UnityEngine;

namespace Mumei.EditorTools
{
    public class TripoModelImport : AssetPostprocessor
    {
        void OnPreprocessModel()
        {
            if (!assetPath.Replace('\\', '/').Contains("Resources/Models/TripoProtagonist")) return;
            var imp = (ModelImporter)assetImporter;
            imp.globalScale = 1f;
            imp.useFileScale = true;
            imp.animationType = ModelImporterAnimationType.Generic;
            imp.importAnimation = true;
            imp.animationCompression = ModelImporterAnimationCompression.Off;
            imp.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
            imp.materialLocation = ModelImporterMaterialLocation.InPrefab;
            imp.meshCompression = ModelImporterMeshCompression.Off;
            imp.isReadable = true;
        }
    }
}

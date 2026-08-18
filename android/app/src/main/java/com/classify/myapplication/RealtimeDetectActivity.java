package com.classify.myapplication;

import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.camera.core.Camera;
import androidx.camera.core.CameraSelector;
import androidx.camera.core.ImageAnalysis;
import androidx.camera.core.ImageProxy;
import androidx.camera.core.Preview;
import androidx.camera.lifecycle.ProcessCameraProvider;
import androidx.camera.view.PreviewView;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import androidx.lifecycle.LifecycleOwner;

import android.annotation.SuppressLint;
import android.content.pm.PackageManager;
import android.os.Bundle;
import android.util.Log;
import android.util.Size;
import android.widget.TextView;
import android.widget.Toast;

import com.google.common.util.concurrent.ListenableFuture;

import org.pytorch.IValue;
import org.pytorch.LiteModuleLoader;
import org.pytorch.Module;
import org.pytorch.Tensor;
import org.pytorch.torchvision.TensorImageUtils;

import java.io.File;
import java.io.IOException;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.Executor;
import java.util.concurrent.Executors;


public class RealtimeDetectActivity extends AppCompatActivity {

    private ListenableFuture<ProcessCameraProvider> cameraProviderFuture;

    PreviewView previewView;
    TextView textView;

//    private int REQUEST_CODE_PERMISSION = 101;
//    private final String[] REQUIRED_PERMISSIONS = new String[] {"android.permission.CAMERA"};

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_realtime_detect);
        previewView = (PreviewView) findViewById(R.id.cameraView);
        textView =  (TextView) findViewById(R.id.textview);

//        if(!checkPermissions()){
//            ActivityCompat.requestPermissions(this, REQUIRED_PERMISSIONS, REQUEST_CODE_PERMISSION);
//        }
        String model_name = getIntent().getStringExtra("model_name");

        LoadTorchModule(model_name);

        cameraProviderFuture = ProcessCameraProvider.getInstance(this);
        cameraProviderFuture.addListener(()->{
            try{
                ProcessCameraProvider cameraProvider = cameraProviderFuture.get();
                startCamera(cameraProvider);

            } catch (ExecutionException | InterruptedException e){

            }
        }, ContextCompat.getMainExecutor(this));


    }

//    private boolean checkPermissions(){
//        for (String permission: REQUIRED_PERMISSIONS){
//            if (ContextCompat.checkSelfPermission(this,permission) != PackageManager.PERMISSION_GRANTED){
//                return false;
//            }
//        }
//        return true;
//    }

    Executor executor = Executors.newSingleThreadExecutor();

    void startCamera(@NonNull ProcessCameraProvider cameraProvider){
        Preview preview = new Preview.Builder().build();
        CameraSelector cameraSelector = new CameraSelector.Builder().requireLensFacing(CameraSelector.LENS_FACING_BACK).build();
        preview.setSurfaceProvider(previewView.getSurfaceProvider());

        ImageAnalysis imageAnalysis = new ImageAnalysis.Builder().setTargetResolution(new Size(224,224))
                .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST)
                .build();

        imageAnalysis.setAnalyzer(executor, new ImageAnalysis.Analyzer() {
            @Override
            public void analyze(@NonNull ImageProxy image) {
                // 新增：节流逻辑
                long now = System.currentTimeMillis();
                if (now - lastAnalyzeTime < ANALYZE_INTERVAL_MS) {
                    image.close();
                    return;
                }
                lastAnalyzeTime = now;
                analyzeImage(image, image.getImageInfo().getRotationDegrees());
                image.close();
            }
        });

        Camera camera = cameraProvider.bindToLifecycle((LifecycleOwner) this, cameraSelector, preview, imageAnalysis);
    }

    Module module;

    void LoadTorchModule(String fileName){
        try{
            module = LiteModuleLoader.load(MainActivity.assetFilePath(this,fileName));
        } catch (IOException e){
            Log.e("Error","Error reading file",e);
            finish();
        }
    }

    void analyzeImage(ImageProxy image, int rotation){
        // 传入图片，传出分类结果，并显示在界面当中
        @SuppressLint("UnsafeOptInUsageError") Tensor inputTensor = TensorImageUtils.imageYUV420CenterCropToFloat32Tensor(
                image.getImage(), rotation,
                224, 224,
                TensorImageUtils.TORCHVISION_NORM_MEAN_RGB,
                TensorImageUtils.TORCHVISION_NORM_STD_RGB);   // 转换格式至tensor
        // 前向传播
        Tensor outputTensor = module.forward(IValue.from(inputTensor)).toTensor();
        // 获取最大值及其位置
        float[] scores = outputTensor.getDataAsFloatArray();
        float maxScores = -Float.MAX_VALUE;
        int maxScoreIdx = -1;
        for (int i=0; i<scores.length; i++){
            if (scores[i]>maxScores){
                maxScores = scores[i];
                maxScoreIdx = i;
            }
        }
        String className = ImageNetClasses.IMAGENET_CLASSES[maxScoreIdx];
        Log.v("Torch","Detected - "+className);

        runOnUiThread(new Runnable() {
            @Override
            public void run() {
                textView.setText(className);
            }
        });

    }


}
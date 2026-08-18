package com.classify.myapplication;

import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

import android.content.Context;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.net.Uri;
import android.os.Bundle;
import android.provider.ContactsContract;
import android.provider.MediaStore;
import android.view.View;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.RadioButton;
import android.widget.TextView;
import android.widget.Toast;

import org.pytorch.IValue;
import org.pytorch.LiteModuleLoader;
import org.pytorch.MemoryFormat;
import org.pytorch.Module;
import org.pytorch.Tensor;
import org.pytorch.torchvision.TensorImageUtils;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;

public class MainActivity extends AppCompatActivity implements View.OnClickListener {

    Button button_show_photo, button_snapshot, button_realtime;

    RadioButton button_mobilenetv3, button_resnet18, button_mobilenetv2_trash;

    ImageView imageView;
    //    int result = 0;
    Bitmap bitmap = null;
    Module module = null;
    String model_name = "mobilenet_v3.pt";

    private int REQUEST_CODE_PERMISSION = 101;
    private final String[] REQUIRED_PERMISSIONS = new String[] {"android.permission.CAMERA"};


    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        String login_mode = getIntent().getStringExtra("login_mode");

        // 按钮绑定
        button_show_photo = (Button) findViewById(R.id.button_show_photo);
        button_snapshot = (Button) findViewById(R.id.button_snapshot);
        button_realtime = (Button) findViewById(R.id.button_realtime);

        imageView = (ImageView) findViewById(R.id.image);

        button_mobilenetv3 = (RadioButton) findViewById(R.id.radioButton_mobilenetv3);
        button_resnet18 = (RadioButton) findViewById(R.id.radioButton_resnet18);
        button_mobilenetv2_trash = (RadioButton) findViewById(R.id.radioButton_mobilenetv2_trash);

        // 按钮监听功能
        button_show_photo.setOnClickListener(this);
        button_mobilenetv3.setOnClickListener(this);
        button_resnet18.setOnClickListener(this);
        button_mobilenetv2_trash.setOnClickListener(this);
        button_snapshot.setOnClickListener(this);
        button_realtime.setOnClickListener(this);

        if (login_mode.equals("vip")){
            Toast.makeText(this,"登录成功",Toast.LENGTH_SHORT).show();
        }
        else if(login_mode.equals("free")){
            button_realtime.setEnabled(false);
            button_snapshot.setEnabled(false);

            AlertDialog.Builder dialog = new AlertDialog.Builder(MainActivity.this);
            dialog.setTitle("游客模式");
            dialog.setMessage("请注册");
            dialog.setCancelable(false);
            dialog.setPositiveButton("了解", new DialogInterface.OnClickListener() {
                @Override
                public void onClick(DialogInterface dialogInterface, int i) {

                }
            });
            dialog.show();

        }


    }

    public void onClick(View v) {

        if (button_resnet18.isChecked()){
            Toast.makeText(this,"使用resnet18",Toast.LENGTH_SHORT).show();
            model_name = "resnet18.pt";
        }
        else if (button_mobilenetv3.isChecked()){
            Toast.makeText(this,"使用mobilenet v3",Toast.LENGTH_SHORT).show();
            model_name = "mobilenet_v3.pt";
        }
        else if (button_mobilenetv2_trash.isChecked()){
            Toast.makeText(this,"使用垃圾分类mobilenet v2",Toast.LENGTH_SHORT).show();
            model_name = "mobilenet_v2.pt";
        }

        switch (v.getId()) {

            case R.id.button_realtime:
//                Toast.makeText(this,"开启新界面",Toast.LENGTH_SHORT).show();
                if(!checkPermissions()){
                    ActivityCompat.requestPermissions(this, REQUIRED_PERMISSIONS, REQUEST_CODE_PERMISSION);
                }




                Intent realtimeIntent = new Intent(MainActivity.this, RealtimeDetectActivity.class);

                realtimeIntent.putExtra("model_name", model_name);
                startActivity(realtimeIntent);

                break;

            case R.id.button_snapshot:

                if(!checkPermissions()){
                    ActivityCompat.requestPermissions(this, REQUIRED_PERMISSIONS, REQUEST_CODE_PERMISSION);
                }
                // 打开相机
                Intent cameraIntent = new Intent(MediaStore.ACTION_IMAGE_CAPTURE);
                startActivityForResult(cameraIntent,002);
                break;


            case R.id.button_show_photo:

                    Intent chooseIntent = new Intent(Intent.ACTION_GET_CONTENT);
                    chooseIntent.setType("image/*");
                    chooseIntent.addCategory(Intent.CATEGORY_OPENABLE);
                    startActivityForResult(chooseIntent, 001);

                break;



        }

    }

    protected void onActivityResult(int requestCode, int resultCode, Intent data){
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode==001){
            //上传文件
            try {
                bitmap = MediaStore.Images.Media.getBitmap(this.getContentResolver(), data.getData());
                imageView.setImageBitmap(bitmap);
            } catch (IOException e) {
                e.printStackTrace();
            }


        }

        else if(requestCode==002 && resultCode==RESULT_OK){
            //打开相机
            bitmap = (Bitmap) data.getExtras().get("data");
            imageView.setImageBitmap(bitmap);
        }



        // 直接进行检测
        // 步骤0：读取模型
        try {
            module = LiteModuleLoader.load(assetFilePath(this,model_name));
        } catch (IOException e) {
            e.printStackTrace();
        }


        // 步骤1： 读取bitmap上的图片，将它变为tensor格式
        final Tensor inputTensor = TensorImageUtils.bitmapToFloat32Tensor(bitmap,
                TensorImageUtils.TORCHVISION_NORM_MEAN_RGB, TensorImageUtils.TORCHVISION_NORM_STD_RGB,
                MemoryFormat.CHANNELS_LAST);

        // 步骤2：前向传播
        final Tensor outputTensor = module.forward(IValue.from(inputTensor)).toTensor();

        // 步骤3：获取tensor输出，转化为float型的java矩阵
        final float[] scores = outputTensor.getDataAsFloatArray();


        // 分析输出结果

        // 寻找最大值的标签,先初始化变量
        float maxScore = -Float.MAX_VALUE;
        int maxScoreIdx = -1;

        // 开始寻找最大值,获取最大值及其索引
        for (int i=0; i<scores.length; i++){
            if (scores[i] > maxScore)
            {
                maxScore = scores[i];
                maxScoreIdx = i;
            }
        }

        String className;
        if (model_name.equals("mobilenet_v2.pt")) {
            className = ImageNetClasses.TRASH_CLASSES_245[maxScoreIdx];
        } else {
            className = ImageNetClasses.IMAGENET_CLASSES[maxScoreIdx];
        }
        // 获取label控件
        TextView textView = findViewById(R.id.label);
        textView.setText(className );








    }

    // 获取文件路径
    public static String assetFilePath(Context context, String assetName) throws IOException {
        File file = new File(context.getFilesDir(), assetName);
        if (file.exists() && file.length() > 0) {
            return file.getAbsolutePath();
        }

        try (InputStream is = context.getAssets().open(assetName)) {
            try (OutputStream os = new FileOutputStream(file)) {
                byte[] buffer = new byte[4 * 1024];
                int read;
                while ((read = is.read(buffer)) != -1) {
                    os.write(buffer, 0, read);
                }
                os.flush();
            }
            return file.getAbsolutePath();
        }
    }

    private boolean checkPermissions(){
        for (String permission: REQUIRED_PERMISSIONS){
            if (ContextCompat.checkSelfPermission(this,permission) != PackageManager.PERMISSION_GRANTED){
                return false;
            }
        }
        return true;
    }




}
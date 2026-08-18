package com.classify.myapplication;

import androidx.appcompat.app.AppCompatActivity;

import android.content.Intent;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.Toast;

public class LoginActivity extends AppCompatActivity implements View.OnClickListener {

    Button button_login, button_free;
    EditText editText_name, editText_password;
    String name=null;
    String password = null;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_login);

        button_login = (Button) findViewById(R.id.buttonLogin);
        button_free = (Button) findViewById(R.id.buttonFree);
        editText_name = (EditText) findViewById(R.id.editTextName);
        editText_password = (EditText) findViewById(R.id.editTextPassword);

        button_login.setOnClickListener(this);
        button_free.setOnClickListener(this);
    }

    public void onClick(View v){
        Intent main_activity = new Intent(this, MainActivity.class);
        switch (v.getId()){
            case R.id.buttonLogin:

                name = editText_name.getText().toString();
                password = editText_password.getText().toString();

                if (name.equals("123") && password.equals("123")) {

                    main_activity.putExtra("login_mode","vip");

//                    Toast.makeText(this, "登录成功", Toast.LENGTH_SHORT).show();
                    startActivity(main_activity);
                }
                else{
                    Toast.makeText(this, "账号或密码出错", Toast.LENGTH_SHORT).show();

                }
                break;
            case R.id.buttonFree:
                main_activity.putExtra("login_mode","free");
//                Toast.makeText(this,"Free",Toast.LENGTH_SHORT).show();
                startActivity(main_activity);
                break;
        }

    }
}
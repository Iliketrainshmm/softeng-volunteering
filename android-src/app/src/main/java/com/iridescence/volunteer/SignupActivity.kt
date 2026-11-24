package com.iridescence.volunteer

import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.enableEdgeToEdge
import com.google.android.material.textfield.TextInputLayout

class SignupActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContentView(R.layout.activity_signup)
        val createBtn: Button = findViewById(R.id.createButton)
        createBtn.setOnClickListener {
            val usernameBox: EditText = findViewById(R.id.usernameBox)
            val password1Box: EditText = findViewById(R.id.passwordBox)
            val password2Box: EditText = findViewById(R.id.confirmPasswordBox)
            val username = usernameBox.text.toString()
            val password1 = password1Box.text.toString()
            val password2 = password2Box.text.toString()

            if (username.isEmpty()) {
                usernameBox.setError("Username cannot be empty")
            }
            else if (password1.isEmpty()) {
                password1Box.setError("Password cannot be empty")
            }
            else if (password2.isEmpty()) {
                password2Box.setError("Password cannot be empty")
            }
            else if (password1 != password2) {
                password2Box.setError("Passwords do not match")
            }
            else {
                startActivity(Intent(this, TaskActivity::class.java))
            }
        }
        val backBtn: Button = findViewById(R.id.backButton)
        backBtn.setOnClickListener {
            finish()
        }
    }
}
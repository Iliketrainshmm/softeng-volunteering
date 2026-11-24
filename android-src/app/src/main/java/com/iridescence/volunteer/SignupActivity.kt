package com.iridescence.volunteer

import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import androidx.activity.ComponentActivity
import androidx.activity.enableEdgeToEdge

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
                usernameBox.error = getString(R.string.error_emptyUsername)
            }
            else if (password1.isEmpty()) {
                password1Box.error = getString(R.string.error_emptyPassword)
            }
            else if (password2.isEmpty()) {
                password2Box.error = getString(R.string.error_emptyPassword)
            }
            else if (password1 != password2) {
                password2Box.error = getString(R.string.error_passwordMatch)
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
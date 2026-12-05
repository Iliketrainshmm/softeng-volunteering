package com.iridescence.volunteer

import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import androidx.activity.ComponentActivity
import androidx.activity.enableEdgeToEdge

class LoginActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContentView(R.layout.activity_login)
        val signinBtn: Button = findViewById(R.id.signinButton)
        signinBtn.setOnClickListener {
            val usernameBox: EditText = findViewById(R.id.usernameBox)
            val passwordBox: EditText = findViewById(R.id.passwordBox)
            val username = usernameBox.text.toString()
            val password = passwordBox.text.toString()
            if (username.isEmpty()) {
                usernameBox.error = getString(R.string.error_emptyUsername)
            }
            else if (password.isEmpty()) {
                passwordBox.error = getString(R.string.error_emptyPassword)
            }
            else {
                startActivity(Intent(this, TaskActivity::class.java))
            }
        }
        val signupBtn: Button = findViewById(R.id.signupButton)
        signupBtn.setOnClickListener {
            startActivity(Intent(this, SignupActivity::class.java))
        }
    }
}

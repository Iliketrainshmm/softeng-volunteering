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
                when (validatePassword(password1)) {
                    0 -> startActivity(Intent(this, TaskActivity::class.java))
                    1 -> password1Box.error = getString(R.string.error_invalidPasswordShort)
                    2 -> password1Box.error = getString(R.string.error_invalidPasswordLong)
                    3 -> password1Box.error = getString(R.string.error_invalidPasswordDigit)
                    4 -> password1Box.error = getString(R.string.error_invalidPasswordSpecial)
                    5 -> password1Box.error = getString(R.string.error_invalidPasswordChar)
                    6 -> password1Box.error = getString(R.string.error_invalidPasswordLetter)
                }
            }
        }
        val backBtn: Button = findViewById(R.id.backButton)
        backBtn.setOnClickListener {
            finish()
        }
    }

    fun validatePassword(password: String): Int {
        if (password.length < 8) {
            return 1
        }
        if (password.length > 128) {
            return 2
        }
        val specialChars = arrayOf('?','!','@','%','.',',',':',';','&','$','-','_','+','=','(',')','[',']','{','}','<','>')
        var hasLetter = false
        var hasDigit = false
        var hasSpecial = false
        for (char in password) {
            if (char.isDigit()) {
                hasDigit = true
            }
            else if (char in specialChars) {
                hasSpecial = true
            }
            else if (char.isLetter()) {
                hasLetter = true
            }
            else {
                return 5
            }
        }
        if (!hasDigit) {
            return 3
        }
        if (!hasSpecial) {
            return 4
        }
        if (!hasLetter) {
            return 6
        }
        return 0
    }
}
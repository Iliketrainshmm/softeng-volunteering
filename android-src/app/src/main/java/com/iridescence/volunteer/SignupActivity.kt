package com.iridescence.volunteer

import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import androidx.activity.ComponentActivity
import androidx.activity.enableEdgeToEdge

const val MIN_PASSWORD_LENGTH = 8
const val MAX_PASSWORD_LENGTH = 128

enum class PasswordStatus {
    VALID,
    INVALID_SHORT,
    INVALID_LONG,
    INVALID_DIGIT,
    INVALID_SPECIAL,
    INVALID_CHAR,
    INVALID_LETTER
}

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
                    PasswordStatus.VALID
                        -> startActivity(Intent(this, TaskActivity::class.java))
                    PasswordStatus.INVALID_SHORT
                        -> password1Box.error = getString(R.string.error_invalidPasswordShort)
                    PasswordStatus.INVALID_LONG
                        -> password1Box.error = getString(R.string.error_invalidPasswordLong)
                    PasswordStatus.INVALID_DIGIT
                        -> password1Box.error = getString(R.string.error_invalidPasswordDigit)
                    PasswordStatus.INVALID_SPECIAL
                        -> password1Box.error = getString(R.string.error_invalidPasswordSpecial)
                    PasswordStatus.INVALID_CHAR
                        -> password1Box.error = getString(R.string.error_invalidPasswordChar)
                    PasswordStatus.INVALID_LETTER
                        -> password1Box.error = getString(R.string.error_invalidPasswordLetter)
                }
            }
        }
        val backBtn: Button = findViewById(R.id.backButton)
        backBtn.setOnClickListener {
            finish()
        }
    }

    fun validatePassword(password: String): PasswordStatus {
        if (password.length < MIN_PASSWORD_LENGTH) {
            return PasswordStatus.INVALID_SHORT
        }
        if (password.length > MAX_PASSWORD_LENGTH) {
            return PasswordStatus.INVALID_LONG
        }
        val specialChars = arrayOf(
            '?', '!', '@', '%', '.', ',', ':', ';', '&', '$',
            '-', '_', '+', '=', '(', ')', '[', ']', '{', '}', '<', '>'
        )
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
                return PasswordStatus.INVALID_CHAR
            }
        }
        if (!hasDigit) {
            return PasswordStatus.INVALID_DIGIT
        }
        if (!hasSpecial) {
            return PasswordStatus.INVALID_SPECIAL
        }
        if (!hasLetter) {
            return PasswordStatus.INVALID_LETTER
        }
        return PasswordStatus.VALID
    }
}

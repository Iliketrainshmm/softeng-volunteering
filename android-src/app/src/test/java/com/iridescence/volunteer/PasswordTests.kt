package com.iridescence.volunteer

import org.junit.Assert.assertEquals
import org.junit.Test

class PasswordTests {

    @Test
    fun valid() {
        assertEquals(PasswordStatus.VALID, validatePassword("Password1!"))
    }

    @Test
    fun valid_min() {
        assertEquals(PasswordStatus.VALID, validatePassword("Pass1!aB"))
    }

    @Test
    fun valid_max() {
        val password = "Pa1!".repeat(32)
        assertEquals(128, password.length)
        assertEquals(PasswordStatus.VALID, validatePassword(password))
    }

    @Test
    fun invalid_short_empty() {
        assertEquals(PasswordStatus.INVALID_SHORT, validatePassword(""))
    }

    @Test
    fun invalid_short() {
        assertEquals(PasswordStatus.INVALID_SHORT, validatePassword("Pass1!a"))
    }

    @Test
    fun invalid_long() {
        val password = "Pa1!".repeat(32) + "!"
        assertEquals(129, password.length)
        assertEquals(PasswordStatus.INVALID_LONG, validatePassword(password))
    }

    @Test
    fun invalid_digit() {
        assertEquals(PasswordStatus.INVALID_DIGIT, validatePassword("Password!"))
    }

    @Test
    fun invalid_special() {
        assertEquals(PasswordStatus.INVALID_SPECIAL, validatePassword("Password1"))
    }

    @Test
    fun invalid_letter() {
        assertEquals(PasswordStatus.INVALID_LETTER, validatePassword("12345678!"))
    }

    @Test
    fun invalid_char_space() {
        assertEquals(PasswordStatus.INVALID_CHAR, validatePassword("Password 1!"))
    }
}

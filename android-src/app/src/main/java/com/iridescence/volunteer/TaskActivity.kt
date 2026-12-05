package com.iridescence.volunteer

import android.app.Dialog
import android.content.Context
import android.content.DialogInterface
import android.content.Intent
import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.Button
import android.widget.EditText
import android.widget.Toast
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.tooling.preview.Preview
import androidx.core.os.bundleOf
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.fragment.app.DialogFragment
import androidx.lifecycle.ViewModel
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView

class TaskActivity : AppCompatActivity() {
    var dataset = arrayListOf("Task 1 goes here", "I am task 2", "Task 3 3333333")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContentView(R.layout.activity_task)
        ViewCompat.setOnApplyWindowInsetsListener(findViewById(R.id.main)) { v, insets ->
            val systemBars = insets.getInsets(WindowInsetsCompat.Type.systemBars())
            v.setPadding(systemBars.left, systemBars.top, systemBars.right, systemBars.bottom)
            insets
        }
        val taskListAdapter = TaskListAdapter(dataset)

        val recyclerView: RecyclerView = findViewById(R.id.taskRecyclerView)
        recyclerView.layoutManager = LinearLayoutManager(this)
        recyclerView.adapter = taskListAdapter

        val addTaskButton : Button = findViewById(R.id.addTaskButton)
        addTaskButton.setOnClickListener {
            AddTaskDialogFragment().show(supportFragmentManager, "ADDTASK_DIALOG")
        }

        supportFragmentManager.setFragmentResultListener(AddTaskDialogFragment.REQUEST_KEY, this) { _, bundle ->
            val added = bundle.getBoolean(AddTaskDialogFragment.RESULT_ADDED)
            if (added) {
                val currentSize = dataset.size
                bundle.getString(AddTaskDialogFragment.RESULT_TASK)?.let {
                    dataset.add(it)
                    taskListAdapter.setTaskList(dataset)
                    taskListAdapter.notifyItemInserted(currentSize)
                }
            }
        }

        val removeTaskButton : Button = findViewById(R.id.removeTaskButton)
        removeTaskButton.setOnClickListener {
            RemoveTaskDialogFragment().show(supportFragmentManager, "REMOVETASK_DIALOG")
        }

        supportFragmentManager.setFragmentResultListener(RemoveTaskDialogFragment.REQUEST_KEY, this) { _, bundle ->
            val removed = bundle.getBoolean(RemoveTaskDialogFragment.RESULT_REMOVED)
            if (removed) {
                var tasksRemoved = 0
                val tasksSelected = bundle.getIntArray(RemoveTaskDialogFragment.RESULT_TASKS)
                if (tasksSelected != null) {
                    for (index in tasksSelected) {
                        if (index - tasksRemoved >= dataset.size) {
                            break
                        }
                        dataset.removeAt(index - tasksRemoved)
                        tasksRemoved++
                    }
                    taskListAdapter.setTaskList(dataset)
                    taskListAdapter.notifyDataSetChanged()
                }
            }
        }

        val logOutBtn: Button = findViewById(R.id.backButton)
        logOutBtn.setOnClickListener {
            startActivity(Intent(this, LoginActivity::class.java))
            finishAffinity()
        }
    }
}

class AddTaskDialogFragment : DialogFragment() {

    companion object {
        const val REQUEST_KEY = "addTaskRequest"
        const val RESULT_TASK = "taskResult"
        const val RESULT_ADDED = "taskAdded"
    }

    override fun onCreateDialog(savedInstanceState: Bundle?): Dialog {
        val builder = AlertDialog.Builder(requireContext())
        val inflater = requireActivity().layoutInflater
        val view = inflater.inflate(R.layout.popup_addtask, null)
        builder
            .setView(view)
            .setPositiveButton(R.string.btn_add) { _, _ ->
                val taskNameBox: EditText = view.findViewById(R.id.taskNameBox)
                val taskName = taskNameBox.text.toString()
                parentFragmentManager.setFragmentResult(
                    REQUEST_KEY,
                    bundleOf(RESULT_TASK to taskName, RESULT_ADDED to true),
                )
                parentFragmentManager.setFragmentResult(
                    REQUEST_KEY,
                    bundleOf(RESULT_TASK to taskName, RESULT_ADDED to true)
                )
            }
            .setNegativeButton(R.string.btn_cancel) { _, _ ->
                parentFragmentManager.setFragmentResult(REQUEST_KEY, bundleOf(RESULT_ADDED to false))
                dismiss()
            }
        return builder.create()
    }
}

class RemoveTaskDialogFragment : DialogFragment() {

    companion object {
        const val REQUEST_KEY = "removeTaskRequest"
        const val RESULT_TASKS = "tasksSelected"
        const val RESULT_REMOVED = "taskRemoved"
    }

    override fun onCreateDialog(savedInstanceState: Bundle?): Dialog {
        val builder = AlertDialog.Builder(requireContext())
        builder
            .setTitle(R.string.tasks_removeTaskPrompt)
            .setPositiveButton(R.string.btn_yes) { _, _ ->
                val selectedTasks = IntArray(2)
                selectedTasks[0] = 1
                selectedTasks[1] = 2
                parentFragmentManager.setFragmentResult(
                    REQUEST_KEY,
                    bundleOf(RESULT_TASKS to selectedTasks, RESULT_REMOVED to true)
                )
            }
            .setNegativeButton(R.string.btn_cancel) { _, _ ->
                parentFragmentManager.setFragmentResult(REQUEST_KEY, bundleOf(RESULT_REMOVED to false))
                dismiss()
            }
        return builder.create()
    }
}

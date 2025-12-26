"use client";

import { use } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { casesAPI, tasksAPI } from "@/lib/api-client";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import type { TaskStatus } from "@trackwise/shared";
import { ArrowLeft, CheckCircle2, Circle, Clock, XCircle } from "lucide-react";

const statusColors = {
  OPEN: "bg-blue-100 text-blue-800",
  IN_PROGRESS: "bg-yellow-100 text-yellow-800",
  WAITING: "bg-purple-100 text-purple-800",
  DONE: "bg-green-100 text-green-800",
  CANCELED: "bg-gray-100 text-gray-800",
};

const taskStatusIcons = {
  TODO: Circle,
  DOING: Clock,
  DONE: CheckCircle2,
  BLOCKED: XCircle,
};

const taskStatusColors = {
  TODO: "text-gray-500",
  DOING: "text-blue-500",
  DONE: "text-green-500",
  BLOCKED: "text-red-500",
};

export default function CaseDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = use(params);
  const queryClient = useQueryClient();

  const { data: caseData, isLoading, error } = useQuery({
    queryKey: ["case", id],
    queryFn: () => casesAPI.get(id),
  });

  const { data: timeline } = useQuery({
    queryKey: ["case-timeline", id],
    queryFn: () => casesAPI.getTimeline(id),
  });

  const updateTaskMutation = useMutation({
    mutationFn: ({ taskId, status }: { taskId: string; status: TaskStatus }) =>
      tasksAPI.update(taskId, { status }),
    onMutate: async ({ taskId, status }) => {
      // Cancel outgoing refetches
      await queryClient.cancelQueries({ queryKey: ["case-timeline", id] });

      // Snapshot previous value
      const previousTimeline = queryClient.getQueryData(["case-timeline", id]);

      // Optimistically update
      queryClient.setQueryData(["case-timeline", id], (old: any) => {
        if (!old) return old;
        return {
          ...old,
          items: old.items.map((item: any) =>
            item.type === "task" && item.data.id === taskId
              ? { ...item, data: { ...item.data, status } }
              : item
          ),
        };
      });

      return { previousTimeline };
    },
    onError: (err, variables, context) => {
      // Rollback on error
      if (context?.previousTimeline) {
        queryClient.setQueryData(["case-timeline", id], context.previousTimeline);
      }
    },
    onSettled: () => {
      // Refetch after mutation
      queryClient.invalidateQueries({ queryKey: ["case-timeline", id] });
    },
  });

  if (error) {
    return (
      <div className="space-y-6">
        <Link href="/dashboard/cases">
          <Button variant="ghost" size="sm">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Cases
          </Button>
        </Link>
        <Card>
          <CardContent className="pt-6">
            <p className="text-destructive">Error loading case: {error.message}</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  if (isLoading || !caseData) {
    return (
      <div className="space-y-6">
        <p className="text-muted-foreground">Loading case...</p>
      </div>
    );
  }

  const tasks = timeline?.items.filter((item) => item.type === "task") || [];
  const states = timeline?.items.filter((item) => item.type === "state") || [];
  const events = timeline?.items.filter((item) => item.type === "event") || [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <Link href="/dashboard/cases">
          <Button variant="ghost" size="sm" className="mb-4">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Cases
          </Button>
        </Link>
        
        <div className="flex items-start justify-between">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <h2 className="text-3xl font-bold tracking-tight">{caseData.title}</h2>
              <span className={`px-3 py-1 rounded-full text-sm font-medium ${statusColors[caseData.status]}`}>
                {caseData.status.replace("_", " ")}
              </span>
            </div>
            <div className="flex items-center gap-4 text-muted-foreground">
              <span>{caseData.type}</span>
              {caseData.merchantName && (
                <>
                  <span>•</span>
                  <span>{caseData.merchantName}</span>
                </>
              )}
              <span>•</span>
              <span className={`font-medium ${
                caseData.priority === "HIGH" ? "text-red-600" :
                caseData.priority === "MEDIUM" ? "text-orange-600" :
                "text-gray-600"
              }`}>
                {caseData.priority} Priority
              </span>
            </div>
          </div>
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        {/* Tasks Panel */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>Tasks</CardTitle>
                <CardDescription>{tasks.length} tasks</CardDescription>
              </div>
              <Button size="sm">Add Task</Button>
            </div>
          </CardHeader>
          <CardContent>
            {tasks.length > 0 ? (
              <div className="space-y-3">
                {tasks.map((item) => {
                  const task = item.data as any;
                  const Icon = taskStatusIcons[task.status as TaskStatus];
                  return (
                    <div
                      key={task.id}
                      className="flex items-start gap-3 p-3 border rounded-lg"
                    >
                      <button
                        onClick={() => {
                          const nextStatus = task.status === "DONE" ? "TODO" : "DONE";
                          updateTaskMutation.mutate({
                            taskId: task.id,
                            status: nextStatus as TaskStatus,
                          });
                        }}
                        className={`mt-0.5 ${taskStatusColors[task.status as TaskStatus]}`}
                      >
                        <Icon className="h-5 w-5" />
                      </button>
                      <div className="flex-1 min-w-0">
                        <p className={`font-medium ${task.status === "DONE" ? "line-through text-muted-foreground" : ""}`}>
                          {task.title}
                        </p>
                        {task.dueAt && (
                          <p className="text-xs text-muted-foreground mt-1">
                            Due: {new Date(task.dueAt).toLocaleDateString()}
                          </p>
                        )}
                      </div>
                      <span className={`text-xs px-2 py-1 rounded ${
                        task.status === "DONE" ? "bg-green-100 text-green-800" :
                        task.status === "DOING" ? "bg-blue-100 text-blue-800" :
                        task.status === "BLOCKED" ? "bg-red-100 text-red-800" :
                        "bg-gray-100 text-gray-800"
                      }`}>
                        {task.status}
                      </span>
                    </div>
                  );
                })}
              </div>
            ) : (
              <p className="text-sm text-muted-foreground">No tasks yet</p>
            )}
          </CardContent>
        </Card>

        {/* States Panel */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>States</CardTitle>
                <CardDescription>Current and past states</CardDescription>
              </div>
              <Button size="sm">Update State</Button>
            </div>
          </CardHeader>
          <CardContent>
            {states.length > 0 ? (
              <div className="space-y-3">
                {states.map((item, index) => {
                  const state = item.data as any;
                  return (
                    <div
                      key={state.id}
                      className={`p-3 border rounded-lg ${
                        state.stateStatus === "ACTIVE" ? "border-blue-500 bg-blue-50" : ""
                      }`}
                    >
                      <div className="flex items-center justify-between mb-1">
                        <p className="font-medium">{state.stateKey}</p>
                        <span className={`text-xs px-2 py-1 rounded ${
                          state.stateStatus === "ACTIVE" ? "bg-blue-100 text-blue-800" :
                          state.stateStatus === "COMPLETED" ? "bg-green-100 text-green-800" :
                          "bg-red-100 text-red-800"
                        }`}>
                          {state.stateStatus}
                        </span>
                      </div>
                      {state.notes && (
                        <p className="text-sm text-muted-foreground">{state.notes}</p>
                      )}
                      <p className="text-xs text-muted-foreground mt-2">
                        Started: {new Date(state.startedAt).toLocaleDateString()}
                        {state.endedAt && ` • Ended: ${new Date(state.endedAt).toLocaleDateString()}`}
                      </p>
                    </div>
                  );
                })}
              </div>
            ) : (
              <p className="text-sm text-muted-foreground">No states yet</p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Timeline */}
      <Card>
        <CardHeader>
          <CardTitle>Timeline</CardTitle>
          <CardDescription>All events, tasks, and state changes</CardDescription>
        </CardHeader>
        <CardContent>
          {timeline && timeline.items.length > 0 ? (
            <div className="space-y-4">
              {timeline.items.map((item, index) => {
                if (item.type === "event") {
                  const event = item.data as any;
                  return (
                    <div key={event.id} className="flex gap-3">
                      <div className="flex flex-col items-center">
                        <div className="h-8 w-8 rounded-full bg-blue-100 flex items-center justify-center">
                          <div className="h-3 w-3 rounded-full bg-blue-500" />
                        </div>
                        {index < timeline.items.length - 1 && (
                          <div className="w-0.5 flex-1 bg-gray-200 min-h-[20px]" />
                        )}
                      </div>
                      <div className="flex-1 pb-4">
                        <p className="font-medium">{event.message}</p>
                        <p className="text-xs text-muted-foreground mt-1">
                          {new Date(event.createdAt).toLocaleString()}
                        </p>
                      </div>
                    </div>
                  );
                }
                return null;
              })}
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">No timeline items</p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}


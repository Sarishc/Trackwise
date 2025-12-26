"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { casesAPI } from "@/lib/api-client";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import type { CaseStatus, CaseType, Priority } from "@trackwise/shared";

const statusColors = {
  OPEN: "bg-blue-100 text-blue-800",
  IN_PROGRESS: "bg-yellow-100 text-yellow-800",
  WAITING: "bg-purple-100 text-purple-800",
  DONE: "bg-green-100 text-green-800",
  CANCELED: "bg-gray-100 text-gray-800",
};

const priorityColors = {
  LOW: "text-gray-600",
  MEDIUM: "text-orange-600",
  HIGH: "text-red-600",
};

const typeLabels = {
  BILL: "Bill",
  RENEWAL: "Renewal",
  RETURN: "Return",
  DISPUTE: "Dispute",
  APPOINTMENT: "Appointment",
  WARRANTY: "Warranty",
  OTHER: "Other",
};

export default function CasesPage() {
  const [statusFilter, setStatusFilter] = useState<CaseStatus | undefined>();
  const [typeFilter, setTypeFilter] = useState<CaseType | undefined>();
  const [priorityFilter, setPriorityFilter] = useState<Priority | undefined>();

  const { data, isLoading, error } = useQuery({
    queryKey: ["cases", { status: statusFilter, type: typeFilter, priority: priorityFilter }],
    queryFn: () => casesAPI.list({
      status: statusFilter,
      type: typeFilter,
      priority: priorityFilter,
    }),
  });

  if (error) {
    return (
      <div className="space-y-6">
        <h2 className="text-3xl font-bold tracking-tight">Cases</h2>
        <Card>
          <CardContent className="pt-6">
            <p className="text-destructive">Error loading cases: {error.message}</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-3xl font-bold tracking-tight">Cases</h2>
        <Button>New Case</Button>
      </div>

      {/* Filters */}
      <Card>
        <CardHeader>
          <CardTitle>Filters</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap gap-4">
            <div>
              <label className="text-sm font-medium">Status</label>
              <select
                className="ml-2 border rounded px-3 py-1"
                value={statusFilter || ""}
                onChange={(e) => setStatusFilter(e.target.value as CaseStatus || undefined)}
              >
                <option value="">All</option>
                <option value="OPEN">Open</option>
                <option value="IN_PROGRESS">In Progress</option>
                <option value="WAITING">Waiting</option>
                <option value="DONE">Done</option>
                <option value="CANCELED">Canceled</option>
              </select>
            </div>
            
            <div>
              <label className="text-sm font-medium">Type</label>
              <select
                className="ml-2 border rounded px-3 py-1"
                value={typeFilter || ""}
                onChange={(e) => setTypeFilter(e.target.value as CaseType || undefined)}
              >
                <option value="">All</option>
                <option value="BILL">Bill</option>
                <option value="RENEWAL">Renewal</option>
                <option value="RETURN">Return</option>
                <option value="DISPUTE">Dispute</option>
                <option value="APPOINTMENT">Appointment</option>
                <option value="WARRANTY">Warranty</option>
                <option value="OTHER">Other</option>
              </select>
            </div>
            
            <div>
              <label className="text-sm font-medium">Priority</label>
              <select
                className="ml-2 border rounded px-3 py-1"
                value={priorityFilter || ""}
                onChange={(e) => setPriorityFilter(e.target.value as Priority || undefined)}
              >
                <option value="">All</option>
                <option value="LOW">Low</option>
                <option value="MEDIUM">Medium</option>
                <option value="HIGH">High</option>
              </select>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Cases List */}
      <Card>
        <CardHeader>
          <CardTitle>All Cases</CardTitle>
          <CardDescription>
            {isLoading ? "Loading..." : `${data?.total || 0} cases found`}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <p className="text-muted-foreground">Loading cases...</p>
          ) : data && data.items.length > 0 ? (
            <div className="space-y-4">
              {data.items.map((caseItem) => (
                <Link
                  key={caseItem.id}
                  href={`/dashboard/cases/${caseItem.id}`}
                  className="block"
                >
                  <div className="border rounded-lg p-4 hover:bg-gray-50 transition-colors">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <h3 className="text-lg font-semibold">{caseItem.title}</h3>
                          <span className={`px-2 py-1 rounded-full text-xs font-medium ${statusColors[caseItem.status]}`}>
                            {caseItem.status.replace("_", " ")}
                          </span>
                        </div>
                        <div className="flex items-center gap-4 text-sm text-muted-foreground">
                          <span>{typeLabels[caseItem.type]}</span>
                          {caseItem.merchantName && (
                            <>
                              <span>•</span>
                              <span>{caseItem.merchantName}</span>
                            </>
                          )}
                          <span>•</span>
                          <span className={priorityColors[caseItem.priority]}>
                            {caseItem.priority} Priority
                          </span>
                        </div>
                      </div>
                      <div className="text-sm text-muted-foreground">
                        {new Date(caseItem.createdAt).toLocaleDateString()}
                      </div>
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          ) : (
            <p className="text-muted-foreground">No cases found. Create your first case to get started!</p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}


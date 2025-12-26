"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { artifactsAPI } from "@/lib/api-client";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { Mail, Plus, ExternalLink } from "lucide-react";
import { useRouter } from "next/navigation";

export default function InboxPage() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const [creatingCaseId, setCreatingCaseId] = useState<string | null>(null);

  const { data, isLoading, error } = useQuery({
    queryKey: ["artifacts", "EMAIL"],
    queryFn: () => artifactsAPI.list({ kind: "EMAIL", pageSize: 50 }),
  });

  const createCaseMutation = useMutation({
    mutationFn: ({ artifactId, data }: { artifactId: string; data: any }) =>
      artifactsAPI.createCaseFrom(artifactId, data),
    onSuccess: (newCase) => {
      queryClient.invalidateQueries({ queryKey: ["cases"] });
      // Redirect to new case
      router.push(`/dashboard/cases/${newCase.id}`);
    },
    onSettled: () => {
      setCreatingCaseId(null);
    },
  });

  const handleCreateCase = (artifact: any) => {
    setCreatingCaseId(artifact.id);
    
    // Guess merchant name from email sender
    let merchantName = "Unknown";
    if (artifact.contentJson?.from) {
      const fromEmail = artifact.contentJson.from;
      // Extract domain or first part of email
      const match = fromEmail.match(/@([^.]+)/);
      if (match) {
        merchantName = match[1].charAt(0).toUpperCase() + match[1].slice(1);
      }
    }
    
    createCaseMutation.mutate({
      artifactId: artifact.id,
      data: {
        title: artifact.title,
        type: "OTHER",
        priority: "MEDIUM",
      },
    });
  };

  const extractMerchantGuess = (artifact: any): string => {
    if (!artifact.contentJson?.from) return "Unknown";
    
    const fromEmail = artifact.contentJson.from;
    // Try to extract company name from email
    const match = fromEmail.match(/@([^.]+)/);
    if (match) {
      const domain = match[1];
      return domain.charAt(0).toUpperCase() + domain.slice(1);
    }
    return fromEmail.split("@")[0];
  };

  if (error) {
    return (
      <div className="space-y-6">
        <h2 className="text-3xl font-bold tracking-tight">Inbox</h2>
        <Card>
          <CardContent className="pt-6">
            <p className="text-destructive">Error loading emails: {error.message}</p>
            <p className="text-sm text-muted-foreground mt-2">
              Make sure you've connected Gmail on the{" "}
              <Link href="/dashboard/connections" className="underline">
                Connections page
              </Link>
            </p>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold tracking-tight">Inbox</h2>
          <p className="text-muted-foreground">
            Recent emails from your connected accounts
          </p>
        </div>
        <Link href="/dashboard/connections">
          <Button variant="outline">
            <Mail className="mr-2 h-4 w-4" />
            Manage Connections
          </Button>
        </Link>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Email Inbox</CardTitle>
          <CardDescription>
            {isLoading
              ? "Loading emails..."
              : `${data?.total || 0} emails found`}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <p className="text-muted-foreground">Loading emails...</p>
          ) : data && data.items.length > 0 ? (
            <div className="space-y-3">
              {data.items.map((artifact: any) => {
                const merchantGuess = extractMerchantGuess(artifact);
                const from = artifact.contentJson?.from || "Unknown sender";
                const date = new Date(artifact.occurredAt);
                
                return (
                  <div
                    key={artifact.id}
                    className="border rounded-lg p-4 hover:bg-gray-50 transition-colors"
                  >
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-1">
                          <Mail className="h-4 w-4 text-gray-500 flex-shrink-0" />
                          <h3 className="font-semibold truncate">{artifact.title}</h3>
                        </div>
                        <div className="flex flex-wrap items-center gap-3 text-sm text-muted-foreground mb-2">
                          <span className="font-medium">From: {from}</span>
                          <span>•</span>
                          <span>Merchant: {merchantGuess}</span>
                          <span>•</span>
                          <span>{date.toLocaleDateString()}</span>
                        </div>
                        {artifact.contentText && (
                          <p className="text-sm text-gray-600 line-clamp-2">
                            {artifact.contentText}
                          </p>
                        )}
                      </div>
                      <div className="flex flex-col gap-2">
                        <Button
                          size="sm"
                          onClick={() => handleCreateCase(artifact)}
                          disabled={creatingCaseId === artifact.id}
                        >
                          {creatingCaseId === artifact.id ? (
                            <>Creating...</>
                          ) : (
                            <>
                              <Plus className="mr-1 h-3 w-3" />
                              Create Case
                            </>
                          )}
                        </Button>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          ) : (
            <div className="text-center py-8">
              <Mail className="h-12 w-12 text-gray-300 mx-auto mb-3" />
              <p className="text-muted-foreground mb-4">
                No emails found. Connect your Gmail account to import emails.
              </p>
              <Link href="/dashboard/connections">
                <Button>
                  <Mail className="mr-2 h-4 w-4" />
                  Connect Gmail
                </Button>
              </Link>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}


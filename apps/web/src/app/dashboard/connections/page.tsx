"use client";

import { useState, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useSearchParams } from "next/navigation";
import { oauthAPI, syncAPI } from "@/lib/api-client";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Mail, Calendar, CheckCircle2, XCircle, RefreshCw } from "lucide-react";

export default function ConnectionsPage() {
  const searchParams = useSearchParams();
  const queryClient = useQueryClient();
  const [syncingGmail, setSyncingGmail] = useState(false);

  // Show success/error messages from OAuth callback
  useEffect(() => {
    const success = searchParams.get("success");
    const error = searchParams.get("error");
    const provider = searchParams.get("provider");

    if (success === "true") {
      // Refetch connections
      queryClient.invalidateQueries({ queryKey: ["connections"] });
      // Could show a toast notification here
    }
    if (error) {
      // Could show error toast here
      console.error("OAuth error:", error);
    }
  }, [searchParams, queryClient]);

  const { data: connectionsData } = useQuery({
    queryKey: ["connections"],
    queryFn: () => oauthAPI.listConnections(),
  });

  const { data: gmailStatus } = useQuery({
    queryKey: ["gmail-status"],
    queryFn: () => syncAPI.getGmailStatus(),
  });

  const startOAuth = async (provider: "gmail" | "calendar") => {
    try {
      const response = await oauthAPI.startGoogle(provider);
      window.location.href = response.authorization_url;
    } catch (error) {
      console.error("Failed to start OAuth:", error);
    }
  };

  const disconnectMutation = useMutation({
    mutationFn: (connectionId: string) => oauthAPI.disconnect(connectionId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["connections"] });
      queryClient.invalidateQueries({ queryKey: ["gmail-status"] });
    },
  });

  const triggerSync = async () => {
    setSyncingGmail(true);
    try {
      await syncAPI.triggerGmail();
      // Refetch status after a delay
      setTimeout(() => {
        queryClient.invalidateQueries({ queryKey: ["gmail-status"] });
        setSyncingGmail(false);
      }, 2000);
    } catch (error) {
      console.error("Failed to trigger sync:", error);
      setSyncingGmail(false);
    }
  };

  const connections = connectionsData?.connections || [];
  const gmailConnection = connections.find((c: any) => c.provider === "google_gmail");
  const calendarConnection = connections.find((c: any) => c.provider === "google_calendar");

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Connections</h2>
        <p className="text-muted-foreground">
          Connect your Gmail and Calendar to automatically import emails and events
        </p>
      </div>

      {/* Gmail Connection */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-red-100 rounded-lg">
                <Mail className="h-6 w-6 text-red-600" />
              </div>
              <div>
                <CardTitle>Gmail</CardTitle>
                <CardDescription>Import emails automatically</CardDescription>
              </div>
            </div>
            {gmailConnection ? (
              <div className="flex items-center gap-2 text-green-600">
                <CheckCircle2 className="h-5 w-5" />
                <span className="font-medium">Connected</span>
              </div>
            ) : (
              <div className="flex items-center gap-2 text-gray-500">
                <XCircle className="h-5 w-5" />
                <span className="font-medium">Not connected</span>
              </div>
            )}
          </div>
        </CardHeader>
        <CardContent>
          {gmailConnection ? (
            <div className="space-y-4">
              <div className="text-sm space-y-2">
                <p>
                  <span className="font-medium">Account:</span> {gmailConnection.providerUserId}
                </p>
                <p>
                  <span className="font-medium">Status:</span> {gmailConnection.status}
                </p>
                {gmailStatus?.lastSyncAt && (
                  <p>
                    <span className="font-medium">Last synced:</span>{" "}
                    {new Date(gmailStatus.lastSyncAt).toLocaleString()}
                  </p>
                )}
              </div>
              <div className="flex gap-2">
                <Button
                  variant="outline"
                  onClick={triggerSync}
                  disabled={syncingGmail}
                >
                  {syncingGmail ? (
                    <>
                      <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                      Syncing...
                    </>
                  ) : (
                    <>
                      <RefreshCw className="mr-2 h-4 w-4" />
                      Sync Now
                    </>
                  )}
                </Button>
                <Button
                  variant="destructive"
                  onClick={() => disconnectMutation.mutate(gmailConnection.id)}
                >
                  Disconnect
                </Button>
              </div>
            </div>
          ) : (
            <div>
              <p className="text-sm text-muted-foreground mb-4">
                Connect your Gmail account to automatically import emails and create cases from them.
              </p>
              <Button onClick={() => startOAuth("gmail")}>
                <Mail className="mr-2 h-4 w-4" />
                Connect Gmail
              </Button>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Calendar Connection */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-blue-100 rounded-lg">
                <Calendar className="h-6 w-6 text-blue-600" />
              </div>
              <div>
                <CardTitle>Google Calendar</CardTitle>
                <CardDescription>Import calendar events</CardDescription>
              </div>
            </div>
            {calendarConnection ? (
              <div className="flex items-center gap-2 text-green-600">
                <CheckCircle2 className="h-5 w-5" />
                <span className="font-medium">Connected</span>
              </div>
            ) : (
              <div className="flex items-center gap-2 text-gray-500">
                <XCircle className="h-5 w-5" />
                <span className="font-medium">Not connected</span>
              </div>
            )}
          </div>
        </CardHeader>
        <CardContent>
          {calendarConnection ? (
            <div className="space-y-4">
              <div className="text-sm space-y-2">
                <p>
                  <span className="font-medium">Account:</span> {calendarConnection.providerUserId}
                </p>
                <p>
                  <span className="font-medium">Status:</span> {calendarConnection.status}
                </p>
              </div>
              <Button
                variant="destructive"
                onClick={() => disconnectMutation.mutate(calendarConnection.id)}
              >
                Disconnect
              </Button>
            </div>
          ) : (
            <div>
              <p className="text-sm text-muted-foreground mb-4">
                Connect your Google Calendar to import events and track appointments.
              </p>
              <Button onClick={() => startOAuth("calendar")}>
                <Calendar className="mr-2 h-4 w-4" />
                Connect Calendar
              </Button>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}


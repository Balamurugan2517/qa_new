"use client";

import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { CheckCircle, XCircle, Clock, AlertCircle } from "lucide-react";
import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

interface TestCategoryProps {
  name: string;
  passed: number;
  total: number;
  severity: "critical" | "high" | "medium" | "low";
}

const testCategories: TestCategoryProps[] = [
  { name: "Functional", passed: 87, total: 100, severity: "critical" },
  { name: "Security", passed: 92, total: 100, severity: "high" },
  { name: "Performance", passed: 78, total: 100, severity: "medium" },
  { name: "Accessibility", passed: 95, total: 100, severity: "high" },
  { name: "SEO", passed: 100, total: 100, severity: "low" },
];

export function TestResults() {
  const severityColors = {
    critical: "text-red-600",
    high: "text-amber-600",
    medium: "text-blue-600",
    low: "text-green-600",
  };

  return (
    <section className="py-24 bg-background">
      <div className="container mx-auto px-4 md:px-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-3xl md:text-4xl font-bold mb-4">
            Test Coverage & Results
          </h2>
          <p className="text-xl text-muted-foreground max-w-[600px] mx-auto">
            Comprehensive testing across 73 different categories with detailed reporting
          </p>
        </motion.div>

        <div className="grid gap-6 max-w-4xl mx-auto">
          {testCategories.map((category, index) => (
            <motion.div
              key={category.name}
              initial={{ opacity: 0, x: -20 }}
              whileInView={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.5, delay: index * 0.1 }}
              viewport={{ once: true }}
            >
              <Card>
                <CardHeader className="flex flex-row items-center justify-between pb-2">
                  <div>
                    <CardTitle>{category.name}</CardTitle>
                    <CardDescription>
                      {category.passed}/{category.total} tests passed
                    </CardDescription>
                  </div>
                  <Badge variant="outline" className={severityColors[category.severity]}>
                    {category.severity}
                  </Badge>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <Progress value={category.passed} className="h-2" />
                    <div className="flex justify-between text-sm">
                      <span className="text-muted-foreground">Passed</span>
                      <span className="font-medium">{category.passed}%</span>
                      <span className="text-muted-foreground">Failed</span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
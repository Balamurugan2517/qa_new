"use client";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Rocket, Shield, Globe, BarChart3, CheckCircle, Clock } from "lucide-react";
import { motion } from "framer-motion";

const features = [
  {
    icon: Rocket,
    title: "Fast Execution",
    description: "Automated testing with Playwright and Lighthouse. Results in seconds.",
  },
  {
    icon: Globe,
    title: "Universal Coverage",
    description: "Test 73 different categories from accessibility to security.",
  },
  {
    icon: Shield,
    title: "Enterprise Security",
    description: "Secure credential handling, isolated workers, and audit trails.",
  },
  {
    icon: BarChart3,
    title: "Analytics Dashboard",
    description: "Interactive charts and real-time metrics for your QA team.",
  },
  {
    icon: CheckCircle,
    title: "Accurate Results",
    description: "Deterministic testing with AI assistance for insights.",
  },
  {
    icon: Clock,
    title: "Scheduled Runs",
    description: "Automated testing on schedules or git events.",
  },
];

export function FeaturesSection() {
  return (
    <section className="py-24 bg-accent">
      <div className="container mx-auto px-4 md:px-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-3xl md:text-4xl font-bold mb-4">
            Why Choose UWTP?
          </h2>
          <p className="text-xl text-muted-foreground max-w-[600px] mx-auto">
            Built for modern QA teams with the latest open-source tools
          </p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature, index) => (
            <motion.div
              key={feature.title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: index * 0.1 }}
              viewport={{ once: true }}
            >
              <Card className="h-full hover:shadow-lg transition-shadow">
                <CardHeader className="flex flex-row items-start gap-4">
                  <div className="rounded-full bg-primary/10 p-3">
                    <feature.icon className="h-6 w-6 text-primary" />
                  </div>
                  <CardTitle className="text-xl">{feature.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <CardDescription className="text-base">
                    {feature.description}
                  </CardDescription>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

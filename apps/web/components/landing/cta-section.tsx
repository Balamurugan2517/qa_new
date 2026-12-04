"use client";

import { Button } from "@/components/ui/button";
import { Rocket, Globe } from "lucide-react";
import Link from "next/link";
import { motion } from "framer-motion";

export function CtaSection() {
  return (
    <section className="py-24 bg-gradient-to-b from-primary/10 via-background to-background">
      <div className="container mx-auto px-4 md:px-6 text-center">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          whileInView={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5 }}
          viewport={{ once: true }}
          className="max-w-3xl mx-auto bg-card rounded-2xl p-8 md:p-12 shadow-lg border"
        >
          <h2 className="text-3xl md:text-4xl font-bold mb-4">
            Ready to automate your website testing?
          </h2>
          <p className="text-xl text-muted-foreground mb-8">
            Join thousands of QA teams already using UWTP for their quality assurance needs.
          </p>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
            viewport={{ once: true }}
            className="flex flex-col sm:flex-row items-center justify-center gap-4"
          >
            <Button size="lg" className="h-12 px-8" asChild>
              <Link href="/dashboard">
                Start Testing Now
                <Rocket className="ml-2 h-4 w-4" />
              </Link>
            </Button>
            <Button variant="outline" size="lg" className="h-12 px-8" asChild>
              <Link href="https://github.com">
                View on GitHub
                <Globe className="ml-2 h-4 w-4" />
              </Link>
            </Button>
          </motion.div>
        </motion.div>
      </div>
    </section>
  );
}

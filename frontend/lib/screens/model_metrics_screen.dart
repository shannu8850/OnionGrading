
import 'package:flutter/material.dart';
import '../services/metrics_service.dart';

class ModelMetricsScreen extends StatelessWidget {
  const ModelMetricsScreen({super.key});

  Widget metricCard(String title, dynamic value) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(18),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              title,
              style: const TextStyle(
                fontSize: 14,
                color: Colors.grey,
              ),
            ),
            const SizedBox(height: 10),
            Text(
              value == null
                  ? '--'
                  : '${(value as num).toStringAsFixed(2)}%',
              style: const TextStyle(
                fontSize: 26,
                fontWeight: FontWeight.bold,
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Model Performance'),
      ),

      body: FutureBuilder<Map<String, dynamic>>(
        future: MetricsService.getMetrics(),

        builder: (context, snapshot) {
          if (snapshot.connectionState ==
              ConnectionState.waiting) {
            return const Center(
              child: CircularProgressIndicator(),
            );
          }

          if (snapshot.hasError) {
            return Center(
              child: Text('Error: ${snapshot.error}'),
            );
          }

          if (!snapshot.hasData) {
            return const Center(
              child: Text('No metrics available'),
            );
          }

          final data = snapshot.data!;

          final modelName = data['model_name'];
          final metrics = data['evaluation_metrics'];

          final totalImages = metrics['total_images'];
          final correctPredictions =
              metrics['correct_predictions'];

          final overallAccuracy =
              metrics['overall_accuracy'];

          final balancedAccuracy =
              metrics['balanced_accuracy'];

          final gradeA = metrics['a_accuracy'];
          final gradeB = metrics['b_accuracy'];
          final gradeC = metrics['c_accuracy'];
          final gradeD = metrics['d_accuracy'];

          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Text(
                modelName ?? 'OnionGrading YOLOv8',
                style: const TextStyle(
                  fontSize: 22,
                  fontWeight: FontWeight.bold,
                ),
              ),

              const SizedBox(height: 5),

              Text(
                'Version: ${data['model_version'] ?? 'Fine-tuned'}',
              ),

              const SizedBox(height: 20),

              Card(
                child: Padding(
                  padding: const EdgeInsets.all(18),
                  child: Column(
                    crossAxisAlignment:
                        CrossAxisAlignment.start,
                    children: [
                      const Text(
                        'Overall Classification Accuracy',
                        style: TextStyle(
                          fontSize: 14,
                          color: Colors.grey,
                        ),
                      ),
                      const SizedBox(height: 8),
                      Text(
                        '${(overallAccuracy as num).toStringAsFixed(2)}%',
                        style: const TextStyle(
                          fontSize: 36,
                          fontWeight: FontWeight.bold,
                          color: Colors.green,
                        ),
                      ),
                      const SizedBox(height: 10),
                      Text(
                        '$correctPredictions / $totalImages correct predictions',
                      ),
                    ],
                  ),
                ),
              ),

              const SizedBox(height: 12),

              const Text(
                'Evaluation Metrics',
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                ),
              ),

              const SizedBox(height: 10),

              GridView.count(
                crossAxisCount: 2,
                shrinkWrap: true,
                physics:
                    const NeverScrollableScrollPhysics(),
                childAspectRatio: 1.5,
                children: [
                  metricCard(
                    'Balanced Accuracy',
                    balancedAccuracy,
                  ),
                  metricCard('Grade A Accuracy', gradeA),
                  metricCard('Grade B Accuracy', gradeB),
                  metricCard('Grade C Accuracy', gradeC),
                  metricCard('Grade D Accuracy', gradeD),
                ],
              ),
            ],
          );
        },
      ),
    );
  }
}

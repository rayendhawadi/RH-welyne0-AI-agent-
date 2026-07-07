.PHONY: evals

evals:
	@mkdir -p reports
	@echo "Lancement des évals — voir README.md pour la liste complète"
	pytest . -v --junitxml=reports/report_$$(date +%Y%m%d_%H%M%S).xml
